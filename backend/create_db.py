import sqlite3

conn = sqlite3.connect("database.db")
c = conn.cursor()

# Farmer users table
c.execute("""
CREATE TABLE IF NOT EXISTS users (
id INTEGER PRIMARY KEY AUTOINCREMENT,
name TEXT,
email TEXT,
password TEXT
)
""")

# Prediction history table
c.execute("""
CREATE TABLE IF NOT EXISTS predictions (
id INTEGER PRIMARY KEY AUTOINCREMENT,
email TEXT,
disease TEXT,
confidence TEXT,
date TEXT
)
""")

conn.commit()
conn.close()

print("Database and tables created successfully!")