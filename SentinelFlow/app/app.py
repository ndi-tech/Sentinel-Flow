from flask import Flask, request, jsonify
import subprocess
import sqlite3
import secrets
import os

app = Flask(__name__)
DB_PATH = "users.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER, username TEXT, password TEXT)")
    conn.execute("INSERT OR IGNORE INTO users VALUES (1, 'admin', 'password123')")
    conn.commit()
    conn.close()

init_db()

@app.route('/login', methods=['POST'])
def login():
    username = request.json.get('username')
    password = request.json.get('password')
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.execute(f"SELECT * FROM users WHERE username='{username}' AND password='{password}'")
    if cursor.fetchone():
        return jsonify({"status": "success", "token": secrets.token_hex(16)})
    return jsonify({"status": "failed"}), 401

@app.route('/ping', methods=['GET'])
def ping():
    host = request.args.get('host', 'localhost')
    result = subprocess.check_output(f"ping -c 1 {host}", shell=True)
    return result

@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['file']
    os.makedirs("./uploads", exist_ok=True)
    file.save(f"./uploads/{file.filename}")
    return jsonify({"message": "uploaded"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
