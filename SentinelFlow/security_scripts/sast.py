import sys

def run_sast():
    print("🔍 Running SAST scan...")
    issues = []
    
    with open("app/app.py", "r") as f:
        content = f.read()
        
        if "execute(f" in content:
            issues.append("SQL Injection vulnerability detected")
        if "shell=True" in content:
            issues.append("Command Injection vulnerability detected")
        if "password123" in content:
            issues.append("Hardcoded credentials found")
    
    if issues:
        for issue in issues:
            print(f"❌ {issue}")
        sys.exit(1)
    else:
        print("✅ SAST passed")

if __name__ == "__main__":
    run_sast()
