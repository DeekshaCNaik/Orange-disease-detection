from flask import Flask, request, render_template, redirect, session, jsonify
from tensorflow.keras.models import load_model
from PIL import Image
import numpy as np
import joblib
import sqlite3
from datetime import datetime
import os
from dotenv import load_dotenv
from groq import Groq

# Load environment variables from the same directory
base_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(base_dir, ".env"))

frontend_dir = os.path.abspath(os.path.join(base_dir, '../frontend'))

app = Flask(__name__, 
            template_folder=os.path.join(frontend_dir, 'templates'),
            static_folder=os.path.join(frontend_dir, 'static'))

app.secret_key = "secret123"

# Initialize Groq client
groq_client = Groq(api_key=os.getenv('GROQ_API_KEY'))

# Upload folder
UPLOAD_FOLDER = os.path.join(frontend_dir, "static/uploads")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Load models from current directory
cnn_model = load_model(os.path.join(base_dir, "cnn_feature_extractor.h5"))
svm_model = joblib.load(os.path.join(base_dir, "svm_classifier.pkl"))

# Class labels
classes = ["blackspot", "canker", "fresh", "greening"]

# Disease Information
disease_details = {
    "Blackspot": {
        "info": "Black Spot is a fungal disease causing dark circular spots on orange peel.",
        "remedy": "Apply recommended fungicides and remove infected fruits.",
        "precaution": "Avoid excessive moisture and ensure good air circulation.",
        "supplements": "Calcium and Potassium fertilizers to strengthen peel and improve resistance.",
        "supplement_link": "https://www.amazon.in/dp/B09MHQVWJV"
    },

    "Canker": {
        "info": "Canker is a bacterial infection that creates raised corky lesions on fruit.",
        "remedy": "Use copper-based bactericides regularly.",
        "precaution": "Disinfect tools and use certified disease-free plants.",
        "supplements": "Copper-based sprays and balanced NPK fertilizers (with lower Nitrogen) to reduce susceptibility.",
        "supplement_link": "https://www.amazon.in/dp/B0CLDL48BC"
    },

    "Greening": {
        "info": "Greening disease affects fruit color and reduces sweetness due to bacterial infection.",
        "remedy": "Control insect vectors like psyllids and remove infected trees.",
        "precaution": "Regular orchard monitoring and vector control measures.",
        "supplements": "Foliar nutrient sprays containing Zinc, Iron, and Manganese to temporarily reduce symptoms.",
        "supplement_link": "https://www.amazon.in/dp/B09QYXC5NN"
    },

    "Fresh": {
        "info": "The orange is healthy and free from visible disease.",
        "remedy": "No treatment required.",
        "precaution": "Maintain proper irrigation and balanced fertilization.",
        "supplements": "Standard citrus fertilizer blend (high Nitrogen and Potassium, moderate Phosphorus, plus micronutrients) to maintain health.",
        "supplement_link": "https://www.amazon.in/dp/B010QBFXP4"
    }
}

# ---------------- HOME ----------------

@app.route("/")
def home():
    return redirect("/dashboard")

# ---------------- REGISTER ----------------

@app.route("/register", methods=["GET","POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        db_path = os.path.join(base_dir, "database.db")
        conn = sqlite3.connect(db_path)
        c = conn.cursor()

        c.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",
                  (name,email,password))

        conn.commit()
        conn.close()

        return redirect("/login")

    return render_template("register.html")

# ---------------- LOGIN ----------------

@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        db_path = os.path.join(base_dir, "database.db")
        conn = sqlite3.connect(db_path)
        c = conn.cursor()

        c.execute("SELECT * FROM users WHERE email=? AND password=?",
                  (email,password))

        user = c.fetchone()
        conn.close()

        if user:
            session["user"] = email
            return redirect("/dashboard")
        else:
            return render_template("login.html", error="Invalid password")

    return render_template("login.html")

# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/login")

    db_path = os.path.join(base_dir, "database.db")
    conn = sqlite3.connect(db_path)
    c = conn.cursor()

    c.execute("SELECT disease FROM predictions WHERE email=?", (session["user"],))
    results = c.fetchall()
    conn.close()

    total = len(results)
    blackspot = sum(1 for row in results if row[0] == "Blackspot")
    canker = sum(1 for row in results if row[0] == "Canker")
    greening = sum(1 for row in results if row[0] == "Greening")
    fresh = sum(1 for row in results if row[0] == "Fresh")

    stats = {
        "total": total,
        "supplements": 16, # number of supplements in store
        "blackspot": blackspot,
        "canker": canker,
        "greening": greening,
        "fresh": fresh
    }

    return render_template("dashboard.html", stats=stats)


# ---------------- RAITHMITHRA CHATBOT ----------------

@app.route("/chat", methods=["POST"])
def chat():
    if "user" not in session:
        return jsonify({"error": "Unauthorized"}), 401

    user_message = request.json.get("message", "")
    if not user_message:
        return jsonify({"error": "Message is required"}), 400

    system_prompt = (
        "You are RaithMithra, an expert and friendly agricultural chatbot designed to assist farmers. "
        "Keep your answers concise, practical, and highly relevant to farming, crop diseases (especially citrus like oranges), "
        "fertilizers, and best agricultural practices. Always speak in a friendly, supportive tone."
    )

    try:
        response = groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            model="llama-3.1-8b-instant", # Fast and capable current model
            temperature=0.7,
            max_tokens=300,
        )
        bot_response = response.choices[0].message.content
        return jsonify({"response": bot_response})
    except Exception as e:
        print(f"Chat error: {e}")
        return jsonify({"error": "Failed to generate response. Please try again later."}), 500


# ---------------- PREDICTION PAGE ----------------

@app.route("/ai_predictor")
def ai_predictor():

    if "user" not in session:
        return redirect("/login")

    return render_template("ai_predictor.html")

# ---------------- PREDICTION ----------------

@app.route("/predict", methods=["POST"])
def predict():

    if "user" not in session:
        return redirect("/login")

    file = request.files["file"]

    if not file:
        return render_template("ai_predictor.html", prediction="No file uploaded")

    filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
    file.save(filepath)

    # Image preprocessing
    img = Image.open(filepath).convert("RGB")
    img = img.resize((150,150))
    img = np.array(img)/255.0
    img = np.expand_dims(img, axis=0)

    # CNN features
    features = cnn_model.predict(img)

    # SVM prediction
    prediction = svm_model.predict(features)
    probability = svm_model.predict_proba(features)

    predicted_class = classes[prediction[0]].capitalize()
    confidence = round(float(np.max(probability))*100,2)

    details = disease_details[predicted_class]

    # Save to database
    db_path = os.path.join(base_dir, "database.db")
    conn = sqlite3.connect(db_path)
    c = conn.cursor()

    date = datetime.now().strftime("%Y-%m-%d %H:%M")

    c.execute(
        "INSERT INTO predictions(email,image,disease,confidence,date) VALUES(?,?,?,?,?)",
        (session["user"], file.filename, predicted_class, confidence, date)
    )

    conn.commit()
    conn.close()

    return render_template(
        "ai_predictor.html",
        prediction=predicted_class,
        confidence=confidence,
        info=details["info"],
        remedy=details["remedy"],
        precaution=details["precaution"],
        supplements=details["supplements"],
        supplement_link=details["supplement_link"],
        image=file.filename
    )

# ---------------- HISTORY ----------------

@app.route("/history")
def history():

    if "user" not in session:
        return redirect("/login")

    db_path = os.path.join(base_dir, "database.db")
    conn = sqlite3.connect(db_path)
    c = conn.cursor()

    c.execute(
        "SELECT image,disease,confidence,date FROM predictions WHERE email=?",
        (session["user"],)
    )

    data = c.fetchall()
    conn.close()

    return render_template("history.html", data=data)

# ---------------- SUPPLEMENTS STORE ----------------

@app.route("/supplements")
def supplements():

    if "user" not in session:
        return redirect("/login")

    return render_template("supplements.html")

# ---------------- ADMIN DASHBOARD ----------------

@app.route("/admin")
def admin():

    db_path = os.path.join(base_dir, "database.db")
    conn = sqlite3.connect(db_path)
    c = conn.cursor()

    c.execute("SELECT email,image,disease,confidence,date FROM predictions")

    data = c.fetchall()
    conn.close()

    return render_template("admin.html", data=data)

# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():

    session.pop("user",None)
    return redirect("/login")

# ---------------- RUN APP ----------------

if __name__ == "__main__":
    app.run(debug=True)
