import sys

def analyze_logs():
    print("í´– AI Analyzing logs for anomalies...")
    
    try:
        with open("logs/runtime.log", "r") as f:
            logs = f.read()
    except:
        logs = "No logs available"
    
    anomalies = []
    if "sql" in logs.lower():
        anomalies.append("í´´ SQL injection pattern detected")
    if "subprocess" in logs:
        anomalies.append("í´´ Command execution detected")
    
    if anomalies:
        print("\n".join(anomalies))
    else:
        print("âœ… No anomalies detected")

if __name__ == "__main__":
    analyze_logs()
