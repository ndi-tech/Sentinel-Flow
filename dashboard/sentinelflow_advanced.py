#!/usr/bin/env python3
"""
SentinelFlow Advanced - Powered by Grae-X Labs
Enterprise-grade AI Security Pipeline
"""

import json
import re
import os
import hashlib
import requests
from datetime import datetime
from groq import Groq
from typing import Dict, List, Any

class SentinelFlowAdvanced:
    def __init__(self):
        self.vulnerabilities = []
        self.security_score = 100
        self.scan_history = []
        
        # Initialize Groq AI
        api_key = os.getenv('GROQ_API_KEY')
        if api_key:
            self.groq_client = Groq(api_key=api_key)
            print("✅ Grae-X Labs AI Engine Initialized")
        else:
            self.groq_client = None
            print("⚠️ GROQ_API_KEY not set")
    
    def run_comprehensive_sast(self):
        """Advanced SAST with multiple patterns"""
        print("\n🔍 Grae-X Labs Advanced SAST Scanner")
        print("─" * 50)
        issues = []
        
        try:
            with open("app/app.py", "r") as f:
                content = f.read()
                lines = content.split('\n')
                
                # 1. SQL Injection Patterns
                sql_patterns = [
                    (r"execute\(f['\"]", "Direct string formatting in SQL"),
                    (r"execute\(\"", "String concatenation in SQL"),
                    (r"\$\w+", "Variable interpolation in query")
                ]
                
                for i, line in enumerate(lines, 1):
                    for pattern, desc in sql_patterns:
                        if re.search(pattern, line):
                            issues.append({
                                "id": f"SQL-{i}",
                                "name": "SQL Injection",
                                "severity": "CRITICAL",
                                "cvss": 9.8,
                                "location": f"app.py:{i}",
                                "description": desc,
                                "line": line.strip(),
                                "fix": "Use parameterized queries with ? placeholders"
                            })
                            self.security_score -= 25
                            break
                
                # 2. Command Injection Patterns
                cmd_patterns = [
                    (r"subprocess.*shell=True", "Shell=True in subprocess"),
                    (r"os\.system\(", "Direct system call"),
                    (r"eval\(", "Eval usage"),
                    (r"exec\(", "Exec usage")
                ]
                
                for i, line in enumerate(lines, 1):
                    for pattern, desc in cmd_patterns:
                        if re.search(pattern, line):
                            issues.append({
                                "id": f"CMD-{i}",
                                "name": "Command Injection",
                                "severity": "CRITICAL",
                                "cvss": 9.0,
                                "location": f"app.py:{i}",
                                "description": desc,
                                "line": line.strip(),
                                "fix": "Use subprocess.run with list arguments"
                            })
                            self.security_score -= 25
                            break
                
                # 3. Secret Detection
                secret_patterns = [
                    (r"password\s*=\s*['\"][^'\"]+['\"]", "Hardcoded password"),
                    (r"api_key\s*=\s*['\"][^'\"]+['\"]", "API key in code"),
                    (r"token\s*=\s*['\"][^'\"]+['\"]", "Auth token hardcoded"),
                    (r"secret\s*=\s*['\"][^'\"]+['\"]", "Secret key in code")
                ]
                
                for i, line in enumerate(lines, 1):
                    for pattern, desc in secret_patterns:
                        if re.search(pattern, line, re.IGNORECASE):
                            issues.append({
                                "id": f"SEC-{i}",
                                "name": "Hardcoded Secret",
                                "severity": "HIGH",
                                "cvss": 7.5,
                                "location": f"app.py:{i}",
                                "description": desc,
                                "line": line.strip(),
                                "fix": "Use environment variables or secrets manager"
                            })
                            self.security_score -= 20
                            break
                
                # 4. Security Headers Check
                if "X-Frame-Options" not in content:
                    issues.append({
                        "id": "HEADER-001",
                        "name": "Missing Security Headers",
                        "severity": "MEDIUM",
                        "cvss": 5.3,
                        "location": "app.py",
                        "description": "No security headers configured",
                        "fix": "Add @app.after_request to set security headers"
                    })
                    self.security_score -= 10
                
                # 5. Debug Mode Check
                if "debug=True" in content or "DEBUG=True" in content:
                    issues.append({
                        "id": "DEBUG-001",
                        "name": "Debug Mode Enabled",
                        "severity": "MEDIUM",
                        "cvss": 5.0,
                        "location": "app.py",
                        "description": "Debug mode enabled in production",
                        "fix": "Set debug=False in production"
                    })
                    self.security_score -= 10
                
                # 6. Rate Limiting Check
                if "@limiter" not in content and "rate_limit" not in content:
                    issues.append({
                        "id": "RATE-001",
                        "name": "No Rate Limiting",
                        "severity": "LOW",
                        "cvss": 4.0,
                        "location": "app.py",
                        "description": "No rate limiting on endpoints",
                        "fix": "Implement rate limiting with Flask-Limiter"
                    })
                    self.security_score -= 5
                    
        except FileNotFoundError:
            print("❌ app/app.py not found!")
            
        self.vulnerabilities = issues
        return issues
    
    def ai_deep_analysis(self):
        """Deep AI analysis with Groq"""
        if not self.groq_client or not self.vulnerabilities:
            return None
        
        try:
            print("\n🧠 Grae-X Labs AI Deep Analysis")
            print("─" * 50)
            
            vuln_details = "\n".join([
                f"Vulnerability: {v['name']}\n"
                f"Severity: {v['severity']}\n"
                f"CVSS: {v['cvss']}\n"
                f"Location: {v['location']}\n"
                f"Code: {v.get('line', 'N/A')}\n"
                for v in self.vulnerabilities[:3]
            ])
            
            response = self.groq_client.chat.completions.create(
                model="mixtral-8x7b-32768",
                messages=[
                    {"role": "system", "content": "You are a senior security architect at Grae-X Labs. Provide expert security analysis."},
                    {"role": "user", "content": f"""Perform deep security analysis:

{vuln_details}

Provide:
1. ATTACK SCENARIO: How an attacker could exploit this
2. BUSINESS IMPACT: Potential damage to organization
3. REMEDIATION STEPS: Detailed fix with code examples
4. PREVENTION: How to avoid in the future

Be concise but thorough."""}
                ],
                temperature=0.3,
                max_tokens=800
            )
            
            ai_response = response.choices[0].message.content
            
            print("\n🤖 AI Security Report:")
            print(ai_response)
            print("\n" + "─" * 50)
            
            return ai_response
            
        except Exception as e:
            print(f"❌ AI Error: {e}")
            return None
    
    def calculate_risk_metrics(self):
        """Calculate advanced risk metrics"""
        critical_count = len([v for v in self.vulnerabilities if v['severity'] == 'CRITICAL'])
        high_count = len([v for v in self.vulnerabilities if v['severity'] == 'HIGH'])
        
        risk_score = (critical_count * 40) + (high_count * 20)
        risk_level = "CRITICAL" if risk_score > 60 else "HIGH" if risk_score > 30 else "MODERATE"
        
        return {
            "risk_score": min(100, risk_score),
            "risk_level": risk_level,
            "time_to_fix_hours": (critical_count * 4) + (high_count * 2),
            "cves_found": len([v for v in self.vulnerabilities if v['id'].startswith('CVE')])
        }
    
    def generate_scan_report(self, ai_insights=None):
        """Generate comprehensive scan report"""
        risk_metrics = self.calculate_risk_metrics()
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "scanner": "SentinelFlow Advanced",
            "powered_by": "Grae-X Labs",
            "security_score": max(0, self.security_score),
            "risk_assessment": risk_metrics,
            "summary": {
                "total_vulnerabilities": len(self.vulnerabilities),
                "critical": len([v for v in self.vulnerabilities if v['severity'] == 'CRITICAL']),
                "high": len([v for v in self.vulnerabilities if v['severity'] == 'HIGH']),
                "medium": len([v for v in self.vulnerabilities if v['severity'] == 'MEDIUM']),
                "low": len([v for v in self.vulnerabilities if v['severity'] == 'LOW'])
            },
            "vulnerabilities": self.vulnerabilities,
            "ai_insights": ai_insights or "AI analysis available with GROQ_API_KEY",
            "remediation_priority": [
                v for v in self.vulnerabilities 
                if v['severity'] in ['CRITICAL', 'HIGH']
            ],
            "compliance_checks": {
                "OWASP_Top_10": "Failed",
                "CWE_25": "Failed",
                "SANS_25": "Failed"
            }
        }
        
        # Save report
        os.makedirs("dashboard", exist_ok=True)
        with open("dashboard/advanced_report.json", "w") as f:
            json.dump(report, f, indent=2)
        
        return report
    
    def run(self):
        """Run complete advanced security pipeline"""
        print("\n" + "="*60)
        print("🦉 SENTINELFLOW ADVANCED")
        print("Powered by Grae-X Labs")
        print("="*60)
        
        # Run scans
        self.run_comprehensive_sast()
        
        # AI analysis
        ai_insights = self.ai_deep_analysis()
        
        # Generate report
        report = self.generate_scan_report(ai_insights)
        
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
        print(f"  🔵 Low: {report['summary']['low']}")
        print("\n" + "="*60)
        
        return report

if __name__ == "__main__":
    scanner = SentinelFlowAdvanced()
    scanner.run()
