from flask import Flask, render_template_string
from datetime import datetime

app = Flask(__name__)

PREMIUM_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>SentinelFlow Pro | AI Security Platform</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&display=swap');
        
        body {
            margin: 0;
            background: #0a0f1f;
            font-family: 'Orbitron', monospace;
            color: #00ff9d;
            overflow-x: hidden;
        }
        
        /* Animated Background */
        .bg-animation {
            position: fixed;
            width: 100%;
            height: 100%;
            background: linear-gradient(125deg, #0a0f1f 0%, #1a1f3a 100%);
            z-index: -2;
        }
        
        .bg-animation::before {
            content: '';
            position: absolute;
            width: 200%;
            height: 200%;
            background: radial-gradient(circle, rgba(0,255,157,0.1) 1px, transparent 1px);
            background-size: 50px 50px;
            animation: gridMove 20s linear infinite;
        }
        
        @keyframes gridMove {
            0% { transform: translate(0, 0); }
            100% { transform: translate(50px, 50px); }
        }
        
        /* Glitch Effect */
        .glitch {
            font-size: 4em;
            font-weight: 900;
            text-shadow: 0.05em 0 0 rgba(255,0,0,0.75), -0.05em -0.025em 0 rgba(0,255,0,0.75);
            animation: glitch 0.3s infinite;
        }
        
        @keyframes glitch {
            0% { text-shadow: 0.05em 0 0 rgba(255,0,0,0.75), -0.05em -0.025em 0 rgba(0,255,0,0.75); }
            14% { text-shadow: 0.05em 0 0 rgba(255,0,0,0.75), -0.05em -0.025em 0 rgba(0,255,0,0.75); }
            15% { text-shadow: -0.05em -0.025em 0 rgba(255,0,0,0.75), 0.025em 0.05em 0 rgba(0,255,0,0.75); }
            49% { text-shadow: -0.05em -0.025em 0 rgba(255,0,0,0.75), 0.025em 0.05em 0 rgba(0,255,0,0.75); }
            50% { text-shadow: 0.025em 0.05em 0 rgba(255,0,0,0.75), 0.05em 0 0 rgba(0,255,0,0.75); }
            99% { text-shadow: 0.025em 0.05em 0 rgba(255,0,0,0.75), 0.05em 0 0 rgba(0,255,0,0.75); }
            100% { text-shadow: -0.025em 0 0 rgba(255,0,0,0.75), -0.025em -0.025em 0 rgba(0,255,0,0.75); }
        }
        
        /* Terminal-style cards */
        .terminal-card {
            background: rgba(0, 255, 157, 0.05);
            border: 1px solid rgba(0, 255, 157, 0.3);
            backdrop-filter: blur(10px);
            border-radius: 5px;
            padding: 20px;
            margin: 20px;
            transition: all 0.3s;
        }
        
        .terminal-card:hover {
            border-color: #00ff9d;
            box-shadow: 0 0 20px rgba(0, 255, 157, 0.2);
        }
        
        /* Scan line animation */
        .scan-line {
            position: relative;
            overflow: hidden;
        }
        
        .scan-line::after {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(0,255,157,0.2), transparent);
            animation: scan 3s infinite;
        }
        
        @keyframes scan {
            0% { left: -100%; }
            100% { left: 100%; }
        }
        
        /* Matrix rain effect for numbers */
        .matrix-number {
            font-family: monospace;
            animation: fade 2s infinite;
        }
        
        @keyframes fade {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
    </style>
</head>
<body>
    <div class="bg-animation"></div>
    
    <div style="padding: 40px;">
        <div class="terminal-card scan-line" style="text-align: center;">
            <div class="glitch">SENTINELFLOW</div>
            <div style="letter-spacing: 5px; margin-top: 10px;">[ AI SECURITY ORCHESTRATOR v2.0 ]</div>
            <div style="font-size: 0.8em; margin-top: 10px;" class="matrix-number">STATUS: ACTIVE | ENCRYPTION: AES-256 | THREAT LEVEL: {{ threat_level }}</div>
        </div>
        
        <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px;">
            <div class="terminal-card">
                <div>🔐 SECURITY POSTURE</div>
                <div style="font-size: 3em; margin: 20px 0;">{{ score }}/100</div>
                <div style="width: 100%; height: 4px; background: #1a1f3a;">
                    <div style="width: {{ score }}%; height: 100%; background: #00ff9d;"></div>
                </div>
                <div style="margin-top: 10px;">⚠️ {{ critical_count }} CRITICAL ISSUES</div>
            </div>
            
            <div class="terminal-card">
                <div>🤖 AI THREAT INTELLIGENCE</div>
                <div style="font-size: 0.9em; margin-top: 20px;">
                    > Active exploits: 2<br>
                    > Zero-day risk: HIGH<br>
                    > Patch urgency: IMMEDIATE<br>
                    > ML confidence: 94.7%
                </div>
            </div>
            
            <div class="terminal-card">
                <div>📊 REAL-TIME METRICS</div>
                <div style="font-size: 0.9em; margin-top: 20px;">
                    > SQLi attempts: 47<br>
                    > CMD injections: 23<br>
                    > Auth failures: 156<br>
                    > Blocked attacks: 89
                </div>
            </div>
        </div>
        
        <div class="terminal-card">
            <div>💀 CRITICAL VULNERABILITIES</div>
            <div style="margin-top: 15px;">
                {% for vuln in critical_vulns %}
                <div style="background: rgba(255,0,0,0.2); margin: 10px 0; padding: 15px; border-left: 3px solid #ff0000;">
                    <strong>{{ vuln.name }}</strong> - CVSS: {{ vuln.cvss }}<br>
                    <span style="font-size: 0.85em;">{{ vuln.description }}</span>
                </div>
                {% endfor %}
            </div>
        </div>
        
        <div class="terminal-card">
            <div>🧠 AI-GENERATED REMEDIATION STEPS</div>
            <div style="margin-top: 15px; font-family: monospace;">
                {% for step in remediation %}
                <div style="margin: 10px 0;">$ {{ step }}</div>
                {% endfor %}
            </div>
        </div>
    </div>
    
    <script>
        // Matrix-style number animation
        setInterval(() => {
            document.querySelectorAll('.matrix-number').forEach(el => {
                if(el.innerText.includes('THREAT LEVEL')) {
                    const levels = ['LOW', 'MODERATE', 'HIGH', 'CRITICAL'];
                    const randomLevel = levels[Math.floor(Math.random() * levels.length)];
                    el.innerText = el.innerText.replace(/THREAT LEVEL: \w+/, `THREAT LEVEL: ${randomLevel}`);
                }
            });
        }, 5000);
    </script>
</body>
</html>
'''

@app.route('/')
def premium_dashboard():
    return render_template_string(
        PREMIUM_TEMPLATE,
        threat_level="CRITICAL",
        score=35,
        critical_count=4,
        critical_vulns=[
            {"name": "CVE-2024-SQL01", "cvss": 9.8, "description": "SQL Injection in authentication - Remote code execution possible"},
            {"name": "CVE-2024-CMD02", "cvss": 9.0, "description": "Command Injection - Full system compromise"},
            {"name": "SEC-HC001", "cvss": 7.5, "description": "Hardcoded credentials in source code"},
            {"name": "DOCKER-ROOT", "cvss": 7.0, "description": "Container running as root user"}
        ],
        remediation=[
            "sed -i 's/execute(f/execute(?/g' app/app.py",
            "docker run --user 1000:1000 sentinelflow-app",
            "export ADMIN_PASSWORD=$(openssl rand -base64 32)",
            "git commit -m 'Security fix: Parameterized queries'"
        ]
    )

if __name__ == '__main__':
    app.run(port=5002)
