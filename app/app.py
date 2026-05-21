from flask import Flask, request, jsonify
import subprocess
import sqlite3
import os

app = Flask(__name__)

# Intentional vulnerabilities for testing
DB_PATH = "users.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER, username TEXT, password TEXT)")
    conn.execute("INSERT OR IGNORE INTO users VALUES (1, 'admin', 'admin123')")
    conn.execute("INSERT OR IGNORE INTO users VALUES (2, 'user', 'password123')")
    conn.commit()
    conn.close()

init_db()

@app.route('/login', methods=['POST'])
def login():
    username = request.json.get('username')
    password = request.json.get('password')
    
    # VULNERABILITY 1: SQL Injection
    conn = sqlite3.connect(DB_PATH)
    query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
    cursor = conn.execute(query)
    
    if cursor.fetchone():
        return jsonify({"status": "success", "message": "Login successful"})
    return jsonify({"status": "failed", "message": "Invalid credentials"}), 401

@app.route('/ping', methods=['GET'])
def ping():
    # VULNERABILITY 2: Command Injection
    host = request.args.get('host', 'localhost')
    result = subprocess.check_output(f"ping -c 1 {host}", shell=True)
    return result

@app.route('/upload', methods=['POST'])
def upload():
    # VULNERABILITY 3: No file validation
    file = request.files['file']
    os.makedirs("./uploads", exist_ok=True)
    file.save(f"./uploads/{file.filename}")
    return jsonify({"message": "File uploaded successfully"})

@app.route('/config')
def config():
    # VULNERABILITY 4: Exposed sensitive info
    return jsonify({
        "debug": True,
        "secret_key": "hardcoded-secret-key-123",
        "api_key": "sk-test-12345"
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
