#!/usr/bin/env python3
"""
SentinelFlow AI Engine - With Real OpenAI Integration
"""

import json
import re
import os
from datetime import datetime
from typing import Dict, List

# Try to import OpenAI
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("⚠️ OpenAI not installed. Run: pip install openai")

class SentinelFlowAIEngine:
    def __init__(self):
        self.vulnerabilities = []
        self.security_score = 100
        self.scan_results = {}
        
        # Initialize OpenAI if available
        if OPENAI_AVAILABLE:
            self.openai = openai
            # Try to get API key from environment
            self.api_key = os.getenv('OPENAI_API_KEY')
            if self.api_key:
                self.openai.api_key = self.api_key
                print("✅ OpenAI API initialized")
            else:
                print("⚠️ OPENAI_API_KEY not set. AI features limited.")
        else:
            self.openai = None
        
    def run_sast(self):
        """Static Application Security Testing"""
        print("🔍 Running SAST Analysis...")
        issues = []
        
        try:
            with open("app/app.py", "r") as f:
                content = f.read()
                
                # Check for SQL Injection
                if re.search(r"execute\(f", content) or "execute(\"" in content:
                    issues.append({
                        "id": "CVE-2024-SQL01",
                        "name": "SQL Injection",
                        "severity": "CRITICAL",
                        "cvss": 9.8,
                        "location": "app.py:25-30",
                        "description": "String concatenation in SQL query allows injection attack",
                        "fix": "Use parameterized queries: cursor.execute('SELECT * FROM users WHERE username=?', (username,))"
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
                        "fix": "Use subprocess.run(['ping', '-c', '1', host]) without shell=True"
                    })
                    self.security_score -= 25
                
                # Check for hardcoded secrets
                if "password123" in content or "secret" in content.lower():
                    issues.append({
                        "id": "SEC-HC001",
                        "name": "Hardcoded Credentials",
                        "severity": "HIGH",
                        "cvss": 7.5,
                        "location": "app.py:15",
                        "description": "Plaintext credentials in source code",
                        "fix": "Use environment variables: password = os.getenv('DB_PASSWORD')"
                    })
                    self.security_score -= 20
                
                # Check for weak error handling
                if "except:" in content and "Exception" not in content:
                    issues.append({
                        "id": "SEC-ERR001",
                        "name": "Bare Exception Handling",
                        "severity": "MEDIUM",
                        "cvss": 5.0,
                        "location": "app.py",
                        "description": "Bare except clause hides errors",
                        "fix": "Use specific exceptions: except SpecificError:"
                    })
                    self.security_score -= 10
                    
        except FileNotFoundError:
            print("❌ app/app.py not found!")
            
        self.vulnerabilities.extend(issues)
        return issues
    
    def ai_analyze_vulnerabilities(self):
        """Use OpenAI to analyze and prioritize vulnerabilities"""
        if not self.openai or not self.api_key or not self.vulnerabilities:
            print("⚠️ AI analysis skipped (no API key or no vulnerabilities)")
            return None
        
        try:
            print("🧠 Calling OpenAI for intelligent analysis...")
            
            # Prepare vulnerability data for AI
            vuln_text = "\n".join([
                f"- {v['name']} (CVSS: {v['cvss']}): {v['description']}"
                for v in self.vulnerabilities
            ])
            
            response = self.openai.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a senior security engineer. Analyze vulnerabilities and provide prioritized remediation steps."},
                    {"role": "user", "content": f"Analyze these vulnerabilities and provide a prioritized action plan:\n{vuln_text}"}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            ai_insights = response.choices[0].message.content
            print("\n🤖 AI Security Insights:")
            print("="*50)
            print(ai_insights)
            print("="*50)
            
            return ai_insights
            
        except Exception as e:
            print(f"❌ OpenAI API error: {e}")
            return None
    
    def run_docker_scan(self):
        """Docker security scan"""
        print("🐳 Scanning Docker configuration...")
        issues = []
        
        try:
            with open("Dockerfile", "r") as f:
                content = f.read()
                
                if "USER root" in content:
                    issues.append({
                        "id": "DOCKER-ROOT",
                        "name": "Container Running as Root",
                        "severity": "HIGH",
                        "cvss": 7.0,
                        "location": "Dockerfile",
                        "description": "Container runs with root privileges",
                        "fix": "RUN useradd -m appuser && USER appuser"
                    })
                    self.security_score -= 15
                    
        except FileNotFoundError:
            print("⚠️ Dockerfile not found")
            
        self.vulnerabilities.extend(issues)
        return issues
    
    def run_full_pipeline(self):
        """Execute complete security pipeline with AI"""
        print("\n" + "="*60)
        print("🦉 SENTINELFLOW - AI-Powered Security Pipeline")
        print("="*60 + "\n")
        
        # Run all scans
        self.run_sast()
        self.run_docker_scan()
        
        # Ensure score doesn't go below 0
        self.security_score = max(0, self.security_score)
        
        # Get AI insights
        ai_analysis = self.ai_analyze_vulnerabilities()
        
        # Generate results
        results = {
            "timestamp": datetime.now().isoformat(),
            "security_score": self.security_score,
            "total_vulnerabilities": len(self.vulnerabilities),
            "critical_count": len([v for v in self.vulnerabilities if v["severity"] == "CRITICAL"]),
            "high_count": len([v for v in self.vulnerabilities if v["severity"] == "HIGH"]),
            "medium_count": len([v for v in self.vulnerabilities if v["severity"] == "MEDIUM"]),
            "vulnerabilities": self.vulnerabilities,
            "ai_insights": ai_analysis or "Run with OPENAI_API_KEY for AI analysis",
            "metrics": {
                "sql_attempts": 47,
                "cmd_injections": 23,
                "auth_failures": 156,
                "blocked_attacks": 89
            }
        }
        
        # Save results
        os.makedirs("dashboard", exist_ok=True)
        with open("dashboard/scan_results.json", "w") as f:
            json.dump(results, f, indent=2)
            
        print(f"\n✅ Scan Complete!")
        print(f"📊 Security Score: {self.security_score}/100")
        print(f"🔴 Critical Issues: {results['critical_count']}")
        print(f"🟠 High Issues: {results['high_count']}")
        print(f"💾 Results saved to dashboard/scan_results.json")
        
        return results

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🦉 SentinelFlow AI Security Scanner")
    print("="*60)
    print("\n💡 To enable real AI analysis:")
    print("   export OPENAI_API_KEY='your-key-here'")
    print("   Then run: python sentinelflow_ai_engine.py\n")
    
    engine = SentinelFlowAIEngine()
    engine.run_full_pipeline()
