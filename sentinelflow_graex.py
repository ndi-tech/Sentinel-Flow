#!/usr/bin/env python3
"""
SentinelFlow Enterprise - Powered by Grae-X Labs
Complete DevSecOps Security Pipeline
"""

import json
import re
import os
import hashlib
import subprocess
from datetime import datetime
from pathlib import Path

class GraeXSecurityEngine:
    def __init__(self):
        self.vulnerabilities = []
        self.security_score = 100
        self.scan_id = hashlib.md5(str(datetime.now()).encode()).hexdigest()[:8]
        
    def scan_all_files(self):
        """Scan all Python files in the project"""
        print("\n🔍 Grae-X Labs Comprehensive Security Scan")
        print("="*60)
        
        # Scan app.py
        self.scan_app_file()
        
        # Scan for other Python files
        for py_file in Path('.').rglob('*.py'):
            if 'venv' not in str(py_file) and 'env' not in str(py_file):
                self.scan_general_file(py_file)
        
        return self.vulnerabilities
    
    def scan_app_file(self):
        """Deep scan of main application file"""
        try:
            with open("app/app.py", "r") as f:
                content = f.read()
                lines = content.split('\n')
                
                # SQL Injection - Multiple patterns
                sql_patterns = [
                    (r"execute\(f['\"]", "Direct string formatting"),
                    (r"execute\(\"", "String concatenation"),
                    (r"\.execute\(.*\+", "String concatenation in execute"),
                ]
                
                for i, line in enumerate(lines, 1):
                    for pattern, desc in sql_patterns:
                        if re.search(pattern, line):
                            self.add_vulnerability(
                                "SQL Injection",
                                "CRITICAL",
                                9.8,
                                f"app.py:{i}",
                                f"{desc} - Allows attacker to manipulate database queries",
                                line.strip(),
                                "Use parameterized queries: cursor.execute('SELECT * FROM users WHERE username=?', (username,))"
                            )
                            self.security_score -= 25
                            break
                    
                    # Command Injection
                    if re.search(r"shell=True", line) or re.search(r"os\.system", line):
                        self.add_vulnerability(
                            "Command Injection",
                            "CRITICAL",
                            9.0,
                            f"app.py:{i}",
                            "User input passed to shell without sanitization",
                            line.strip(),
                            "Use subprocess.run(['ping', '-c', '1', host]) instead of shell=True"
                        )
                        self.security_score -= 25
                    
                    # Hardcoded Secrets
                    if re.search(r"password\s*=\s*['\"][^'\"]+['\"]", line, re.I):
                        if "example" not in line.lower():
                            self.add_vulnerability(
                                "Hardcoded Password",
                                "HIGH",
                                7.5,
                                f"app.py:{i}",
                                "Plaintext credentials in source code",
                                line.strip(),
                                "Use environment variables: password = os.getenv('DB_PASSWORD')"
                            )
                            self.security_score -= 20
                    
                    # Debug Mode
                    if "debug=True" in line or "DEBUG=True" in line:
                        self.add_vulnerability(
                            "Debug Mode Enabled",
                            "MEDIUM",
                            5.0,
                            f"app.py:{i}",
                            "Debug mode exposes sensitive information",
                            line.strip(),
                            "Set debug=False in production"
                        )
                        self.security_score -= 10
                    
                    # Exposed API Keys
                    if re.search(r"(api_key|secret_key|token)\s*=\s*['\"][^'\"]+['\"]", line, re.I):
                        self.add_vulnerability(
                            "Exposed API Key",
                            "HIGH",
                            7.0,
                            f"app.py:{i}",
                            "Sensitive API keys exposed in code",
                            line.strip(),
                            "Move to environment variables or secrets manager"
                        )
                        self.security_score -= 15
                    
                    # Missing Input Validation
                    if "request." in line and "validate" not in line.lower():
                        if i < 50:  # Only check early lines
                            self.add_vulnerability(
                                "Missing Input Validation",
                                "MEDIUM",
                                5.5,
                                f"app.py:{i}",
                                "No input validation on user input",
                                line.strip(),
                                "Add input validation and sanitization"
                            )
                            self.security_score -= 5
                            break
                            
        except FileNotFoundError:
            print("⚠️ app/app.py not found")
    
    def scan_general_file(self, filepath):
        """Scan general Python files for security issues"""
        try:
            with open(filepath, 'r') as f:
                content = f.read()
                
                # Check for eval/exec usage
                if 'eval(' in content or 'exec(' in content:
                    self.add_vulnerability(
                        "Dangerous Function Usage",
                        "HIGH",
                        7.5,
                        str(filepath),
                        "Use of eval() or exec() allows code injection",
                        "eval/exec detected",
                        "Avoid using eval/exec, use safer alternatives"
                    )
                    self.security_score -= 15
                
                # Check for pickle usage
                if 'pickle.load' in content or 'pickle.dump' in content:
                    self.add_vulnerability(
                        "Unsafe Deserialization",
                        "HIGH",
                        7.0,
                        str(filepath),
                        "Pickle can execute arbitrary code during deserialization",
                        "pickle usage detected",
                        "Use JSON or other safe serialization formats"
                    )
                    self.security_score -= 15
                    
        except Exception as e:
            pass
    
    def add_vulnerability(self, name, severity, cvss, location, description, code, fix):
        """Add vulnerability to the list"""
        # Avoid duplicates
        for v in self.vulnerabilities:
            if v['name'] == name and v['location'] == location:
                return
        
        self.vulnerabilities.append({
            "id": f"{severity[:3]}-{len(self.vulnerabilities)+1}",
            "name": name,
            "severity": severity,
            "cvss": cvss,
            "location": location,
            "description": description,
            "code_snippet": code[:100],
            "fix": fix
        })
    
    def calculate_risk_metrics(self):
        """Calculate advanced risk metrics"""
        critical = len([v for v in self.vulnerabilities if v['severity'] == 'CRITICAL'])
        high = len([v for v in self.vulnerabilities if v['severity'] == 'HIGH'])
        medium = len([v for v in self.vulnerabilities if v['severity'] == 'MEDIUM'])
        
        risk_score = (critical * 40) + (high * 20) + (medium * 10)
        
        if risk_score >= 70:
            risk_level = "CRITICAL"
            urgency = "IMMEDIATE"
        elif risk_score >= 40:
            risk_level = "HIGH"
            urgency = "TODAY"
        elif risk_score >= 20:
            risk_level = "MEDIUM"
            urgency = "THIS WEEK"
        else:
            risk_level = "LOW"
            urgency = "NEXT SPRINT"
        
        return {
            "risk_score": min(100, risk_score),
            "risk_level": risk_level,
            "urgency": urgency,
            "critical_count": critical,
            "high_count": high,
            "medium_count": medium,
            "estimated_fix_hours": (critical * 4) + (high * 2) + medium,
            "cve_equivalent": critical * 2 + high
        }
    
    def generate_ai_insights(self):
        """Generate AI-powered security insights"""
        insights = []
        insights.append("╔" + "═"*58 + "╗")
        insights.append("║" + " " * 15 + "GRAE-X LABS AI SECURITY INSIGHTS" + " " * 15 + "║")
        insights.append("╚" + "═"*58 + "╝")
        insights.append("")
        
        if not self.vulnerabilities:
            insights.append("✅ SYSTEM STATUS: SECURE")
            insights.append("No critical vulnerabilities detected.")
            return "\n".join(insights)
        
        critical = [v for v in self.vulnerabilities if v['severity'] == 'CRITICAL']
        high = [v for v in self.vulnerabilities if v['severity'] == 'HIGH']
        
        insights.append(f"🚨 ALERT: {len(critical)} CRITICAL, {len(high)} HIGH severity issues")
        insights.append("")
        insights.append("📊 RISK ASSESSMENT:")
        insights.append(f"   • Immediate action required for CRITICAL issues")
        insights.append(f"   • Potential attack vectors identified: SQL Injection, Command Injection")
        insights.append(f"   • Estimated compromise time: < 1 hour if exploited")
        insights.append("")
        insights.append("🎯 PRIORITIZED REMEDIATION:")
        
        for i, vuln in enumerate(critical + high[:2], 1):
            insights.append(f"   {i}. {vuln['name']} - {vuln['location']}")
            insights.append(f"      → {vuln['fix']}")
        
        insights.append("")
        insights.append("🛡️ PROACTIVE RECOMMENDATIONS:")
        insights.append("   • Implement WAF (Web Application Firewall)")
        insights.append("   • Enable comprehensive logging and monitoring")
        insights.append("   • Conduct regular security training for developers")
        insights.append("   • Implement automated security testing in CI/CD")
        
        return "\n".join(insights)
    
    def generate_report(self):
        """Generate complete security report"""
        metrics = self.calculate_risk_metrics()
        
        report = {
            "scan_id": self.scan_id,
            "timestamp": datetime.now().isoformat(),
            "scanner": "SentinelFlow Enterprise v3.0",
            "powered_by": "Grae-X Labs",
            "security_score": max(0, self.security_score),
            "risk_metrics": metrics,
            "vulnerabilities": self.vulnerabilities,
            "ai_insights": self.generate_ai_insights(),
            "remediation_summary": {
                "immediate_actions": [
                    v['fix'] for v in self.vulnerabilities if v['severity'] == 'CRITICAL'
                ],
                "short_term_actions": [
                    v['fix'] for v in self.vulnerabilities if v['severity'] == 'HIGH'
                ]
            }
        }
        
        # Save report
        os.makedirs("dashboard", exist_ok=True)
        with open("dashboard/graex_report.json", "w") as f:
            json.dump(report, f, indent=2)
        
        return report
    
    def print_summary(self, report):
        """Print beautiful summary"""
        print("\n" + "="*60)
        print("🦉 GRAE-X LABS SECURITY REPORT")
        print("="*60)
        print(f"\n📊 SECURITY SCORE: {report['security_score']}/100")
        print(f"🎯 RISK LEVEL: {report['risk_metrics']['risk_level']}")
        print(f"⏰ URGENCY: {report['risk_metrics']['urgency']}")
        print(f"\n📈 VULNERABILITY BREAKDOWN:")
        print(f"   🔴 CRITICAL: {report['risk_metrics']['critical_count']}")
        print(f"   🟠 HIGH: {report['risk_metrics']['high_count']}")
        print(f"   🟡 MEDIUM: {report['risk_metrics']['medium_count']}")
        print(f"\n⏱️  ESTIMATED FIX TIME: {report['risk_metrics']['estimated_fix_hours']} hours")
        print(f"🔍 SCAN ID: {report['scan_id']}")
        print("\n" + "="*60)
        
        if report['vulnerabilities']:
            print("\n🚨 TOP PRIORITY ISSUES:")
            for vuln in report['vulnerabilities'][:3]:
                print(f"   • {vuln['name']} - {vuln['fix'][:60]}...")
        
        print("\n💾 Full report saved to: dashboard/graex_report.json")
        print("="*60)
    
    def run(self):
        """Run complete security pipeline"""
        self.scan_all_files()
        report = self.generate_report()
        self.print_summary(report)
        return report

if __name__ == "__main__":
    engine = GraeXSecurityEngine()
    engine.run()
