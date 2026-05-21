def prioritize_vulns():
    print("🎯 AI Vulnerability Prioritization")
    print("=" * 40)
    print("🔴 HIGH RISK: SQL Injection - Fix immediately")
    print("   → Use parameterized queries")
    print("🔴 HIGH RISK: Command Injection - Fix immediately")
    print("   → Avoid shell=True")
    print("🟡 MEDIUM RISK: Hardcoded credentials")
    print("   → Use environment variables")
    print("🟡 MEDIUM RISK: Running as root in Docker")
    print("   → Create non-root user")

if __name__ == "__main__":
    prioritize_vulns()
