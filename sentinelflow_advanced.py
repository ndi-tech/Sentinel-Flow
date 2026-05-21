#!/usr/bin/env python3
"""
SentinelFlow Advanced - Powered by Grae-X Labs
Enterprise-grade AI Security Pipeline
"""

import json
import re
import os
import sys
from datetime import datetime

class SentinelFlowAdvanced:
    def __init__(self):
        self.vulnerabilities = []
        self.security_score = 100
        
    def run_comprehensive_sast(self):
        """Advanced SAST with multiple patterns"""
        print("\n🔍 Grae-X Labs Advanced SAST Scanner")
        print("─" * 50)
        issues = []
        
        try:
            with open("app/app.py", "r") as f:
                content = f.read()
                lines = content.split('\n')
                
                # 1. SQL Injection Detection
                for i, line in enumerate(lines, 1):
                    if "execute(f" in line or "execute(\"" in line or ".execute(" in line:
                        if "?" not in line and "%s" not in line:
                            issues.append({
                                "id": f"SQL-{i}",
                                "name": "SQL Injection",
                                "severity": "CRITICAL",
                                "cvss": 9.8,
                                "location": f"app.py:{i}",
                                "description": "String concatenation in SQL query allows injection attacks",
                                "line": line.strip()[:100],
                                "fix": "cursor.execute('SELECT * FROM users WHERE username=?', (username,))"
                            })
                            self.security_score -= 25
                            break
                
                # 2. Command Injection Detection
                for i, line in enumerate(lines, 1):
                    if "shell=True" in line or "os.system" in line or "eval(" in line:
                        issues.append({
                            "id": f"CMD-{i}",
                            "name": "Command Injection",
                            "severity": "CRITICAL",
                            "cvss": 9.0,
                            "location": f"app.py:{i}",
                            "description": "User input passed to shell without sanitization",
                            "line": line.strip()[:100],
                            "fix": "subprocess.run(['ping', '-c', '1', host])"
                        })
                        self.security_score -= 25
                        break
                
                # 3. Hardcoded Secrets Detection
                for i, line in enumerate(lines, 1):
                    if "password" in line.lower() and "=" in line and ("'" in line or '"' in line):
                        if "example" not in line.lower():
                            issues.append({
                                "id": f"SEC-{i}",
                                "name": "Hardcoded Credentials",
                                "severity": "HIGH",
                                "cvss": 7.5,
                                "location": f"app.py:{i}",
                                "description": "Plaintext credentials in source code",
                                "line": line.strip()[:100],
                                "fix": "Use environment variables: password = os.getenv('DB_PASSWORD')"
                            })
                            self.security_score -= 20
                            break
                
                # 4. Debug Mode Detection
                for i, line in enumerate(lines, 1):
                    if "debug=True" in line or "DEBUG=True" in line:
                        issues.append({
                            "id": f"DEBUG-{i}",
                            "name": "Debug Mode Enabled",
                            "severity": "MEDIUM",
                            "cvss": 5.0,
                            "location": f"app.py:{i}",
                            "description": "Debug mode enabled which can expose sensitive information",
                            "line": line.strip()[:100],
                            "fix": "Set debug=False in production"
                        })
                        self.security_score -= 10
                        break
                
                # 5. Exposed Secrets in API
                for i, line in enumerate(lines, 1):
                    if "secret_key" in line or "api_key" in line:
                        issues.append({
                            "id": f"EXPOSE-{i}",
                            "name": "Exposed Secret Key",
                            "severity": "HIGH",
                            "cvss": 7.0,
                            "location": f"app.py:{i}",
                            "description": "Sensitive keys exposed in code",
                            "line": line.strip()[:100],
                            "fix": "Move to environment variables or secrets manager"
                        })
                        self.security_score -= 15
                        break
                        
        except FileNotFoundError:
            print("❌ app/app.py not found!")
            return []
        
        self.vulnerabilities = issues
        return issues
    
    def generate_report(self):
        """Generate security report"""
        critical_count = len([v for v in self.vulnerabilities if v['severity'] == 'CRITICAL'])
        high_count = len([v for v in self.vulnerabilities if v['severity'] == 'HIGH'])
        medium_count = len([v for v in self.vulnerabilities if v['severity'] == 'MEDIUM'])
        
        # Calculate risk metrics
        risk_score = (critical_count * 40) + (high_count * 20) + (medium_count * 10)
        risk_level = "CRITICAL" if risk_score > 60 else "HIGH" if risk_score > 30 else "MODERATE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "security_score": max(0, self.security_score),
            "powered_by": "Grae-X Labs",
            "risk_assessment": {
                "risk_score": min(100, risk_score),
                "risk_level": risk_level,
                "time_to_fix_hours": (critical_count * 4) + (high_count * 2) + medium_count,
                "cves_found": critical_count + high_count
            },
            "summary": {
                "total_vulnerabilities": len(self.vulnerabilities),
                "critical": critical_count,
                "high": high_count,
                "medium": medium_count,
                "low": 0
            },
            "vulnerabilities": self.vulnerabilities,
            "ai_insights": self.generate_ai_insights()
        }
        
        # Save report
        os.makedirs("dashboard", exist_ok=True)
        with open("dashboard/advanced_report.json", "w") as f:
            json.dump(report, f, indent=2)
        
        return report
    
    def generate_ai_insights(self):
        """Generate AI-like security insights"""
        if not self.vulnerabilities:
            return "✅ No critical vulnerabilities found. System is secure!"
        
        insights = "🚨 CRITICAL SECURITY ALERTS\n"
        insights += "=" * 40 + "\n\n"
        
        for v in self.vulnerabilities:
            insights += f"📌 {v['name']} (CVSS {v['cvss']})\n"
            insights += f"   Risk: {v['severity']}\n"
            insights += f"   Location: {v['location']}\n"
            insights += f"   Fix: {v['fix']}\n\n"
        
        insights += "🎯 PRIORITY ACTIONS:\n"
        insights += "1. Fix CRITICAL vulnerabilities immediately\n"
        insights += "2. Review and rotate exposed secrets\n"
        insights += "3. Disable debug mode in production\n"
        insights += "4. Implement input validation and parameterized queries\n"
        
        return insights
    
    def run(self):
        """Run complete security pipeline"""
        print("\n" + "="*60)
        print("🦉 SENTINELFLOW ADVANCED")
        print("Powered by Grae-X Labs")
        print("="*60)
        
        # Run scans
        self.run_comprehensive_sast()
        
        # Generate report
        report = self.generate_report()
        
        # Print summary
        print(f"\n📊 Grae-X Labs Security Report")
        print("="*60)
        print(f"Security Score: {report['security_score']}/100")
        print(f"Risk Level: {report['risk_assessment']['risk_level']}")
        print(f"Estimated Fix Time: {report['risk_assessment']['time_to_fix_hours']} hours")
        print(f"\nVulnerabilities Found:")
        print(f"  🔴 Critical: {report['summary']['critical']}")
        print(f"  🟠 High: {report['summary']['high']}")
        print(f"  🟡 Medium: {report['summary']['medium']}")
        print("\n" + "="*60)
        
        return report

if __name__ == "__main__":
    scanner = SentinelFlowAdvanced()
    scanner.run()
