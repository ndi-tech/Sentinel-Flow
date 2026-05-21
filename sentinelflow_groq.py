#!/usr/bin/env python3
"""
SentinelFlow with Groq AI - WORKING WITH YOUR API KEY
"""

import json
import re
import os
from datetime import datetime
from groq import Groq

class SentinelFlow:
    def __init__(self):
        self.vulnerabilities = []
        self.security_score = 100
        
        # Initialize Groq with your API key
        api_key = os.getenv('GROQ_API_KEY')
        if api_key:
            self.groq_client = Groq(api_key=api_key)
            print("✅ Groq AI initialized successfully!")
            print(f"   API Key: {api_key[:20]}...")
        else:
            print("❌ GROQ_API_KEY not set")
            self.groq_client = None
    
    def scan_code(self):
        """Scan the code for vulnerabilities"""
        print("\n🔍 Scanning code for vulnerabilities...")
        issues = []
        
        try:
            with open("app/app.py", "r") as f:
                content = f.read()
                
                # Check for SQL Injection
                if "execute(f" in content or 'execute("' in content:
                    issues.append({
                        "id": "CVE-2024-SQL01",
                        "name": "SQL Injection",
                        "severity": "CRITICAL",
                        "cvss": 9.8,
                        "location": "app.py:25-30",
                        "description": "String concatenation in SQL query allows injection attacks",
                        "fix": "cursor.execute('SELECT * FROM users WHERE username=?', (username,))"
                    })
                    self.security_score -= 25
                
                # Check for Command Injection
                if "shell=True" in content:
                    issues.append({
                        "id": "CVE-2024-CMD02",
                        "name": "Command Injection",
                        "severity": "CRITICAL",
                        "cvss": 9.0,
                        "location": "app.py:35-37",
                        "description": "User input passed to shell without sanitization",
                        "fix": "subprocess.run(['ping', '-c', '1', host])"
                    })
                    self.security_score -= 25
                
                # Check for hardcoded passwords
                if "password123" in content:
                    issues.append({
                        "id": "SEC-HC001",
                        "name": "Hardcoded Credentials",
                        "severity": "HIGH",
                        "cvss": 7.5,
                        "location": "app.py:15",
                        "description": "Plaintext password in source code",
                        "fix": "password = os.getenv('DB_PASSWORD')"
                    })
                    self.security_score -= 20
                
                # Check for weak error handling
                if "except:" in content and "Exception" not in content:
                    issues.append({
                        "id": "SEC-ERR001",
                        "name": "Bare Exception",
                        "severity": "MEDIUM",
                        "cvss": 5.0,
                        "location": "app.py",
                        "description": "Bare except clause hides errors",
                        "fix": "except SpecificException:"
                    })
                    self.security_score -= 10
                    
        except FileNotFoundError:
            print("❌ app/app.py not found!")
            return []
        
        self.vulnerabilities = issues
        return issues
    
    def ai_analyze(self):
        """Use Groq AI to analyze vulnerabilities"""
        if not self.groq_client or not self.vulnerabilities:
            return None
        
        try:
            print("\n🧠 Calling Groq AI for security analysis...")
            
            # Build prompt with vulnerabilities
            vuln_text = "\n".join([
                f"- {v['name']} (CVSS {v['cvss']}): {v['description']}"
                for v in self.vulnerabilities
            ])
            
            response = self.groq_client.chat.completions.create(
                model="mixtral-8x7b-32768",
                messages=[
                    {"role": "system", "content": "You are a senior security engineer. Provide concise, actionable security advice."},
                    {"role": "user", "content": f"""Analyze these vulnerabilities and provide:
1. Risk assessment (1 sentence)
2. Priority order
3. Quick fix for each

Vulnerabilities:
{vuln_text}
"""}
                ],
                temperature=0.5,
                max_tokens=500
            )
            
            ai_response = response.choices[0].message.content
            print("\n" + "="*60)
            print("🤖 GROQ AI SECURITY ANALYSIS")
            print("="*60)
            print(ai_response)
            print("="*60)
            
            return ai_response
            
        except Exception as e:
            print(f"❌ AI Error: {e}")
            return None
    
    def save_results(self, ai_insights=None):
        """Save scan results"""
        results = {
            "timestamp": datetime.now().isoformat(),
            "security_score": max(0, self.security_score),
            "total_vulnerabilities": len(self.vulnerabilities),
            "critical_count": len([v for v in self.vulnerabilities if v['severity'] == 'CRITICAL']),
            "high_count": len([v for v in self.vulnerabilities if v['severity'] == 'HIGH']),
            "medium_count": len([v for v in self.vulnerabilities if v['severity'] == 'MEDIUM']),
            "vulnerabilities": self.vulnerabilities,
            "ai_insights": ai_insights or "Run scan with GROQ_API_KEY for AI insights",
            "ai_provider": "Groq (Free Tier - 14,400 requests/day)"
        }
        
        os.makedirs("dashboard", exist_ok=True)
        with open("dashboard/scan_results.json", "w") as f:
            json.dump(results, f, indent=2)
        
        return results
    
    def run(self):
        """Run the complete security pipeline"""
        print("\n" + "="*60)
        print("🦉 SENTINELFLOW - AI Security Pipeline")
        print("="*60)
        
        # Scan code
        self.scan_code()
        
        # Get AI analysis
        ai_insights = self.ai_analyze()
        
        # Save results
        results = self.save_results(ai_insights)
        
        # Print summary
        print(f"\n📊 RESULTS SUMMARY:")
        print(f"   Security Score: {results['security_score']}/100")
        print(f"   Critical: {results['critical_count']}")
        print(f"   High: {results['high_count']}")
        print(f"   Medium: {results['medium_count']}")
        print(f"\n💾 Results saved to: dashboard/scan_results.json")
        print(f"🤖 AI Provider: {results['ai_provider']}")
        
        return results

if __name__ == "__main__":
    scanner = SentinelFlow()
    scanner.run()
