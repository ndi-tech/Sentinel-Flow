#!/usr/bin/env python3
"""
SentinelFlow with Email Alerts - Complete Integration
"""

import json
import smtplib
import re
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# Load email config
try:
    from email_config import EMAIL_CONFIG
    EMAIL_ENABLED = EMAIL_CONFIG.get('enabled', False)
    print("✅ Email alerts configured")
except:
    EMAIL_ENABLED = False
    print("⚠️ Email config not found")

class SentinelFlowWithAlerts:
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
                            "String concatenation in SQL query",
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
                            "Shell=True in subprocess",
                            "Use subprocess.run(['ping', '-c', '1', host])"
                        )
                        self.security_score -= 25
                    
                    # Hardcoded passwords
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
            print("❌ app/app.py not found")
        
        self.security_score = max(0, self.security_score)
        return self.vulnerabilities
    
    def add_vulnerability(self, name, severity, cvss, location, description, fix):
        """Add vulnerability to list"""
        self.vulnerabilities.append({
            "name": name,
            "severity": severity,
            "cvss": cvss,
            "location": location,
            "description": description,
            "fix": fix,
            "timestamp": datetime.now().isoformat()
        })
    
    def send_email_alert(self):
        """Send email alert for critical vulnerabilities"""
        critical_vulns = [v for v in self.vulnerabilities if v['severity'] == 'CRITICAL']
        
        if not critical_vulns:
            print("\n✅ No critical vulnerabilities - no email sent")
            return
        
        if not EMAIL_ENABLED:
            print("\n⚠️ Email alerts disabled - enable in email_config.py")
            return
        
        try:
            subject = f"🚨 CRITICAL: {len(critical_vulns)} Vulnerabilities Found - Score: {self.security_score}/100"
            
            body = f"""
╔══════════════════════════════════════════════════════════╗
║     SENTINELFLOW CRITICAL SECURITY ALERT                 ║
║     Powered by Grae-X Labs                               ║
╚══════════════════════════════════════════════════════════╝

⚠️ IMMEDIATE ACTION REQUIRED

Security Score: {self.security_score}/100
Total Critical Issues: {len(critical_vulns)}

CRITICAL VULNERABILITIES:
"""
            for i, vuln in enumerate(critical_vulns, 1):
                body += f"""

{i}. {vuln['name']} (CVSS {vuln['cvss']})
   Location: {vuln['location']}
   Description: {vuln['description']}
   FIX: {vuln['fix']}
"""
            
            body += """

ACTION REQUIRED:
================
1. IMMEDIATELY fix all critical vulnerabilities
2. Review the affected code sections
3. Test fixes before deploying to production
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
            
            server = smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port'])
            server.starttls()
            server.login(EMAIL_CONFIG['sender_email'], EMAIL_CONFIG['sender_password'])
            server.send_message(msg)
            server.quit()
            
            print(f"\n✅ EMAIL ALERT SENT to {EMAIL_CONFIG['recipient_email']}")
            print(f"   Subject: {subject}")
            return True
            
        except Exception as e:
            print(f"\n❌ Email failed: {e}")
            return False
    
    def save_report(self):
        """Save scan report"""
        report = {
            "timestamp": datetime.now().isoformat(),
            "security_score": self.security_score,
            "total_vulnerabilities": len(self.vulnerabilities),
            "critical_count": len([v for v in self.vulnerabilities if v['severity'] == 'CRITICAL']),
            "high_count": len([v for v in self.vulnerabilities if v['severity'] == 'HIGH']),
            "vulnerabilities": self.vulnerabilities,
            "email_alert_sent": EMAIL_ENABLED and len([v for v in self.vulnerabilities if v['severity'] == 'CRITICAL']) > 0
        }
        
        os.makedirs("dashboard", exist_ok=True)
        with open("dashboard/scan_report.json", "w") as f:
            json.dump(report, f, indent=2)
        
        return report
    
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
        
        # Send email alert if critical vulnerabilities found
        if len([v for v in self.vulnerabilities if v['severity'] == 'CRITICAL']) > 0:
            print("\n🚨 Critical vulnerabilities detected!")
            self.send_email_alert()
        else:
            print("\n✅ No critical vulnerabilities found")
        
        # Save report
        report = self.save_report()
        
        print(f"\n💾 Report saved: dashboard/scan_report.json")
        print("\n" + "="*60)
        
        return report

if __name__ == "__main__":
    scanner = SentinelFlowWithAlerts()
    scanner.run()
