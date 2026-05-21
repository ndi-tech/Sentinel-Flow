#!/usr/bin/env python3
"""
SentinelFlow with Email Alerts - Working Configuration
"""

import json
import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# Email configuration - UPDATED with correct email
EMAIL_CONFIG = {
    "enabled": True,
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "graeboy20@gmail.com",
    "sender_password": "ivwmovaozstvweec",
    "recipient_email": "graeboy20@gmail.com"
}

print("✅ Email configured for: graeboy20@gmail.com")

class SentinelFlow:
    def __init__(self):
        self.vulnerabilities = []
        self.security_score = 100
        
    def scan_code(self):
        """Scan for vulnerabilities"""
        print("\n🔍 Scanning for vulnerabilities...")
        
        try:
            with open("app/app.py", "r") as f:
                content = f.read()
                lines = content.split('\n')
                
                for i, line in enumerate(lines, 1):
                    # SQL Injection
                    if "execute(f" in line or 'execute("' in line:
                        self.add_vulnerability(
                            "SQL Injection",
                            "CRITICAL",
                            9.8,
                            f"app.py:{i}",
                            "String concatenation in SQL query allows injection attacks",
                            "Use parameterized queries: cursor.execute('SELECT * FROM users WHERE username=?', (username,))"
                        )
                        self.security_score -= 25
                    
                    # Command Injection
                    if "shell=True" in line:
                        self.add_vulnerability(
                            "Command Injection",
                            "CRITICAL",
                            9.0,
                            f"app.py:{i}",
                            "User input passed to shell without sanitization",
                            "Use subprocess.run(['ping', '-c', '1', host]) instead of shell=True"
                        )
                        self.security_score -= 25
                    
                    # Hardcoded passwords
                    if "password" in line.lower() and "=" in line and "example" not in line.lower():
                        if "'" in line or '"' in line:
                            self.add_vulnerability(
                                "Hardcoded Credentials",
                                "HIGH",
                                7.5,
                                f"app.py:{i}",
                                "Plaintext credentials in source code",
                                "Use environment variables: password = os.getenv('DB_PASSWORD')"
                            )
                            self.security_score -= 20
                            
        except FileNotFoundError:
            print("❌ app/app.py not found - creating sample")
            self.create_sample_app()
            return self.scan_code()
        
        self.security_score = max(0, self.security_score)
        return self.vulnerabilities
    
    def create_sample_app(self):
        """Create a sample vulnerable app for testing"""
        os.makedirs("app", exist_ok=True)
        with open("app/app.py", "w") as f:
            f.write('''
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
''')
        print("✅ Sample app created")
    
    def add_vulnerability(self, name, severity, cvss, location, description, fix):
        """Add vulnerability to list"""
        self.vulnerabilities.append({
            "name": name,
            "severity": severity,
            "cvss": cvss,
            "location": location,
            "description": description,
            "fix": fix
        })
    
    def send_email_alert(self):
        """Send email alert for critical vulnerabilities"""
        critical_vulns = [v for v in self.vulnerabilities if v['severity'] == 'CRITICAL']
        
        if not critical_vulns:
            print("\n✅ No critical vulnerabilities - no email sent")
            return False
        
        try:
            subject = f"🚨 CRITICAL: {len(critical_vulns)} Security Vulnerabilities Found!"
            
            body = f"""
╔══════════════════════════════════════════════════════════╗
║     SENTINELFLOW CRITICAL SECURITY ALERT                 ║
║     Powered by Grae-X Labs                               ║
╚══════════════════════════════════════════════════════════╝

⚠️ IMMEDIATE ACTION REQUIRED

Recipient: graeboy20@gmail.com
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Security Score: {self.security_score}/100
Critical Issues: {len(critical_vulns)}

CRITICAL VULNERABILITIES FOUND:
"""
            for i, vuln in enumerate(critical_vulns, 1):
                body += f"""

{i}. {vuln['name']} (CVSS {vuln['cvss']})
   📍 Location: {vuln['location']}
   📝 Description: {vuln['description']}
   🔧 FIX: {vuln['fix']}
"""
            
            body += """

ACTION REQUIRED:
================
1. IMMEDIATELY fix all critical vulnerabilities
2. Review the affected code sections
3. Test fixes before deploying
4. Run another scan to verify fixes

---
SentinelFlow Enterprise Security Platform
Grae-X Labs | Real-time Threat Detection
"""
            
            # Send email
            msg = MIMEMultipart()
            msg['From'] = EMAIL_CONFIG['sender_email']
            msg['To'] = EMAIL_CONFIG['recipient_email']
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))
            
            print("\n📧 Sending email alert to graeboy20@gmail.com...")
            
            server = smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port'])
            server.starttls()
            server.login(EMAIL_CONFIG['sender_email'], EMAIL_CONFIG['sender_password'])
            server.send_message(msg)
            server.quit()
            
            print(f"✅ EMAIL ALERT SENT successfully!")
            return True
            
        except Exception as e:
            print(f"\n❌ Email failed: {e}")
            return False
    
    def run(self):
        """Run complete scan with alerts"""
        print("\n" + "="*60)
        print("🦉 SENTINELFLOW - Security Scan with Email Alerts")
        print("="*60)
        
        # Run scan
        self.scan_code()
        
        # Display results
        print(f"\n📊 SECURITY SCORE: {self.security_score}/100")
        print(f"   Critical: {len([v for v in self.vulnerabilities if v['severity'] == 'CRITICAL'])}")
        print(f"   High: {len([v for v in self.vulnerabilities if v['severity'] == 'HIGH'])}")
        
        # Display vulnerabilities
        for vuln in self.vulnerabilities:
            print(f"\n   🔴 {vuln['name']} ({vuln['severity']})")
            print(f"      📍 {vuln['location']}")
            print(f"      🔧 {vuln['fix'][:80]}...")
        
        # Send email alert if critical vulnerabilities found
        if len([v for v in self.vulnerabilities if v['severity'] == 'CRITICAL']) > 0:
            print("\n🚨 Critical vulnerabilities detected! Sending alert...")
            self.send_email_alert()
        else:
            print("\n✅ No critical vulnerabilities found")
        
        print("\n" + "="*60)
        return self.vulnerabilities

if __name__ == "__main__":
    scanner = SentinelFlow()
    scanner.run()
