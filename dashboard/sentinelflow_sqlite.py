#!/usr/bin/env python3
"""
SentinelFlow Enterprise - With SQLite Database
No server setup - persistent storage
"""

import json
import re
import os
import hashlib
from datetime import datetime, timedelta
from database_models_sqlite import init_database, get_session, ScanResult, VulnerabilityTrend, SecurityMetric
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

class SentinelFlowEnterprise:
    def __init__(self):
        self.vulnerabilities = []
        self.security_score = 100
        self.scan_id = hashlib.md5(str(datetime.now()).encode()).hexdigest()[:8]
        
        # Initialize database
        init_database()
        self.db_session = get_session()
        
        # Email config
        try:
            from email_config import EMAIL_CONFIG
            self.email_config = EMAIL_CONFIG
        except:
            self.email_config = {"enabled": False}
    
    def scan_code(self):
        """Scan for vulnerabilities"""
        print("\n🔍 Scanning for vulnerabilities...")
        
        try:
            with open("app/app.py", "r") as f:
                content = f.read()
                lines = content.split('\n')
                
                for i, line in enumerate(lines, 1):
                    if "execute(f" in line or 'execute("' in line:
                        self.add_vulnerability(
                            "SQL Injection",
                            "CRITICAL",
                            9.8,
                            f"app.py:{i}",
                            "String concatenation in SQL query",
                            "Use parameterized queries: cursor.execute('SELECT * FROM users WHERE username=?', (username,))"
                        )
                        self.security_score -= 25
                    
                    if "shell=True" in line:
                        self.add_vulnerability(
                            "Command Injection",
                            "CRITICAL",
                            9.0,
                            f"app.py:{i}",
                            "Shell=True in subprocess",
                            "Use subprocess.run(['ping', '-c', '1', host])"
                        )
                        self.security_score -= 25
                    
                    if "password" in line.lower() and "=" in line and "example" not in line.lower():
                        if "'" in line or '"' in line:
                            self.add_vulnerability(
                                "Hardcoded Password",
                                "HIGH",
                                7.5,
                                f"app.py:{i}",
                                "Plaintext password in code",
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
        """Create sample vulnerable app"""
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
        print("✅ Sample vulnerable app created")
    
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
    
    def save_to_database(self):
        """Save scan results to SQLite"""
        print("\n💾 Saving scan results to database...")
        
        critical_count = len([v for v in self.vulnerabilities if v['severity'] == 'CRITICAL'])
        high_count = len([v for v in self.vulnerabilities if v['severity'] == 'HIGH'])
        medium_count = len([v for v in self.vulnerabilities if v['severity'] == 'MEDIUM'])
        
        risk_level = "CRITICAL" if critical_count > 0 else "HIGH" if high_count > 0 else "MODERATE"
        fix_hours = (critical_count * 4) + (high_count * 2) + medium_count
        
        # Create scan result record
        scan_record = ScanResult(
            scan_id=self.scan_id,
            timestamp=datetime.now(),
            security_score=self.security_score,
            risk_level=risk_level,
            critical_count=critical_count,
            high_count=high_count,
            medium_count=medium_count,
            low_count=0,
            total_vulnerabilities=len(self.vulnerabilities),
            estimated_fix_hours=fix_hours,
            vulnerabilities_json=json.dumps(self.vulnerabilities)
        )
        
        self.db_session.add(scan_record)
        
        # Save vulnerability trends
        for vuln in self.vulnerabilities:
            trend = VulnerabilityTrend(
                date=datetime.now(),
                vulnerability_type=vuln['name'],
                severity=vuln['severity'],
                count=1,
                scan_id=self.scan_id
            )
            self.db_session.add(trend)
        
        # Save security metrics
        metrics = [
            SecurityMetric(metric_name="security_score", metric_value=self.security_score, tags={"scan_id": self.scan_id}),
            SecurityMetric(metric_name="critical_vulns", metric_value=critical_count, tags={"scan_id": self.scan_id}),
            SecurityMetric(metric_name="fix_time_hours", metric_value=fix_hours, tags={"scan_id": self.scan_id})
        ]
        
        for metric in metrics:
            self.db_session.add(metric)
        
        self.db_session.commit()
        print(f"✅ Scan results saved! (ID: {self.scan_id})")
        print(f"   Database: sentinelflow.db")
    
    def get_historical_trends(self):
        """Get vulnerability trends from database"""
        from sqlalchemy import func
        
        # Get last 7 days of scans
        week_ago = datetime.now() - timedelta(days=7)
        
        trends = self.db_session.query(
            ScanResult.timestamp,
            ScanResult.security_score,
            ScanResult.critical_count
        ).filter(ScanResult.timestamp >= week_ago).order_by(ScanResult.timestamp).all()
        
        return trends
    
    def send_email_alert(self):
        """Send email alert with database summary"""
        critical_vulns = [v for v in self.vulnerabilities if v['severity'] == 'CRITICAL']
        
        if not critical_vulns or not self.email_config.get("enabled"):
            return
        
        try:
            subject = f"🚨 CRITICAL: {len(critical_vulns)} Vulnerabilities - Scan {self.scan_id}"
            
            body = f"""
SentinelFlow Security Alert - Scan ID: {self.scan_id}

SECURITY SCORE: {self.security_score}/100
CRITICAL ISSUES: {len(critical_vulns)}

VULNERABILITIES FOUND:
"""
            for vuln in critical_vulns:
                body += f"\n- {vuln['name']} (CVSS {vuln['cvss']}) at {vuln['location']}"
                body += f"\n  FIX: {vuln['fix']}"
            
            body += f"\n\nFull history stored in sentinelflow.db"
            
            msg = MIMEMultipart()
            msg['From'] = self.email_config['sender_email']
            msg['To'] = self.email_config['recipient_email']
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(self.email_config['smtp_server'], self.email_config['smtp_port'])
            server.starttls()
            server.login(self.email_config['sender_email'], self.email_config['sender_password'])
            server.send_message(msg)
            server.quit()
            
            print(f"✅ Email alert sent")
            
        except Exception as e:
            print(f"❌ Email failed: {e}")
    
    def run(self):
        """Run complete scan with database storage"""
        print("\n" + "="*60)
        print("🦉 SENTINELFLOW ENTERPRISE - With SQLite Database")
        print("="*60)
        
        # Run scan
        self.scan_code()
        
        # Display results
        print(f"\n📊 SECURITY SCORE: {self.security_score}/100")
        critical_count = len([v for v in self.vulnerabilities if v['severity'] == 'CRITICAL'])
        print(f"   Critical Issues: {critical_count}")
        
        # Display vulnerabilities
        for vuln in self.vulnerabilities:
            print(f"\n   🔴 {vuln['name']} ({vuln['severity']})")
            print(f"      📍 {vuln['location']}")
            print(f"      🔧 {vuln['fix'][:80]}...")
        
        # Save to database
        self.save_to_database()
        
        # Send alerts if needed
        if critical_count > 0:
            self.send_email_alert()
        
        # Show historical trends
        trends = self.get_historical_trends()
        if len(trends) > 1:
            print(f"\n📈 Historical Trend (last {len(trends)} scans):")
            for trend in trends[-5:]:
                print(f"   {trend.timestamp.strftime('%Y-%m-%d %H:%M')}: Score {trend.security_score}")
        
        print("\n" + "="*60)
        return self.vulnerabilities

if __name__ == "__main__":
    scanner = SentinelFlowEnterprise()
    scanner.run()
