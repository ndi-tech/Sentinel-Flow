#!/usr/bin/env python3
"""SentinelFlow Core Engine"""

import json
import re
import os
from datetime import datetime

class SentinelFlowEngine:
    def __init__(self):
        self.vulnerabilities = []
        self.security_score = 100

    def run_sast(self):
        print("🔍 Running SAST Analysis...")
        issues = []
        try:
            with open("app/app.py", "r") as f:
                content = f.read()
                if re.search(r"execute\(f", content):
                    issues.append({"id": "CVE-2024-SQL01", "name": "SQL Injection", "severity": "CRITICAL", "cvss": 9.8, "location": "app.py:25-30", "description": "SQL Injection vulnerability"})
                    self.security_score -= 25
                if "shell=True" in content:
                    issues.append({"id": "CVE-2024-CMD02", "name": "Command Injection", "severity": "CRITICAL", "cvss": 9.0, "location": "app.py:35-37", "description": "Command injection"})
                    self.security_score -= 25
                if "password123" in content:
                    issues.append({"id": "SEC-HC001", "name": "Hardcoded Credentials", "severity": "HIGH", "cvss": 7.5, "location": "app.py:15", "description": "Hardcoded password"})
                    self.security_score -= 20
        except FileNotFoundError:
            print("app/app.py not found")
        self.vulnerabilities.extend(issues)
        return issues

    def run_docker_scan(self):
        print("🐳 Scanning Docker...")
        issues = []
        try:
            with open("Dockerfile", "r") as f:
                if "USER root" in f.read():
                    issues.append({"id": "DOCKER-ROOT", "name": "Container as Root", "severity": "HIGH", "cvss": 7.0, "location": "Dockerfile", "description": "Runs as root"})
                    self.security_score -= 15
        except FileNotFoundError:
            pass
        self.vulnerabilities.extend(issues)
        return issues

    def run_secret_scan(self):
        print("🔐 Scanning secrets...")
        issues = []
        try:
            with open("app/app.py", "r") as f:
                if "password" in f.read().lower():
                    issues.append({"id": "SEC-001", "name": "Password in Code", "severity": "MEDIUM", "cvss": 5.5, "location": "app.py", "description": "Password found"})
                    self.security_score -= 10
        except FileNotFoundError:
            pass
        self.vulnerabilities.extend(issues)
        return issues

    def run_full_pipeline(self):
        print("="*50)
        print("🦉 SentinelFlow Running...")
        print("="*50)
        self.run_sast()
        self.run_docker_scan()
        self.run_secret_scan()
        self.security_score = max(0, self.security_score)
        results = {
            "timestamp": datetime.now().isoformat(),
            "security_score": self.security_score,
            "total_vulnerabilities": len(self.vulnerabilities),
            "critical_count": len([v for v in self.vulnerabilities if v["severity"] == "CRITICAL"]),
            "high_count": len([v for v in self.vulnerabilities if v["severity"] == "HIGH"]),
            "vulnerabilities": self.vulnerabilities
        }
        with open("dashboard/scan_results.json", "w") as f:
            json.dump(results, f, indent=2)
        print(f"✅ Score: {self.security_score}/100")
        print(f"🔴 Critical: {results["critical_count"]}")
        return results

if __name__ == "__main__":
    engine = SentinelFlowEngine()
    engine.run_full_pipeline()
