
from flask import Flask, request, jsonify
import subprocess
import sqlite3

app = Flask(__name__)

@app.route('/login', methods=['POST'])
def login():
    username = request.json.get('username')
    password = request.json.get('password')
    conn = sqlite3.connect('users.db')
    # VULNERABILITY: SQL Injection
    cursor = conn.execute(f"SELECT * FROM users WHERE username='{username}' AND password='{password}'")
    return jsonify({"status": "ok"})

@app.route('/ping')
def ping():
    host = request.args.get('host', 'localhost')
    # VULNERABILITY: Command Injection
    result = subprocess.check_output(f"ping -c 1 {host}", shell=True)
    return result

if __name__ == '__main__':
    app.run()
