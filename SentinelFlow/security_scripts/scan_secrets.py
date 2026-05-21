#!/usr/bin/env python3
import subprocess
import sys
import re

def scan_secrets():
    print("🔐 Scanning for secrets...")
    
    issues_found = False
    
    with open("app/app.py", "r") as f:
        content = f.read()
        
        # Check for hardcoded secrets
        if "password123" in content:
            print("❌ Hardcoded password 'password123' found in app.py")
            issues_found = True
        
        if "secret_key" in content and "=" in content:
            print("⚠️ Potential secret key assignment found")
    
    if issues_found:
        sys.exit(1)
    else:
        print("✅ No secrets found")

if __name__ == "__main__":
    scan_secrets()
