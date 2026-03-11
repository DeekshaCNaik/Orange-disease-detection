import numpy as np
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras import layers, models
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score
import joblib

# Image settings
IMG_SIZE = 150
BATCH_SIZE = 32

# Data generator
train_datagen = ImageDataGenerator(rescale=1./255)

train_generator = train_datagen.flow_from_directory(
    'dataset/train',
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    shuffle=False
)

# Build CNN (Feature Extractor only)
cnn_model = models.Sequential([
    layers.Conv2D(32, (3,3), activation='relu', input_shape=(IMG_SIZE,IMG_SIZE,3)),
    layers.MaxPooling2D(2,2),
    layers.Conv2D(64, (3,3), activation='relu'),
    layers.MaxPooling2D(2,2),
    layers.Flatten()
])

# Extract features
features = cnn_model.predict(train_generator)
labels = train_generator.classes

# Train SVM
svm = SVC(kernel='linear', probability=True)
svm.fit(features, labels)

# Save models
cnn_model.save("cnn_feature_extractor.h5")
joblib.dump(svm, "svm_classifier.pkl")

print("Hybrid CNN-SVM Model Trained Successfully!")
