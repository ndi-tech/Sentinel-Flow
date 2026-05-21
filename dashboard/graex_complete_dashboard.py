from flask import Flask, render_template_string, jsonify, request
import json
import subprocess
import sys
import os
from datetime import datetime

app = Flask(__name__)

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Grae-X Labs | SentinelFlow Complete</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            background: linear-gradient(135deg, #0a0e27 0%, #1a0033 100%);
            font-family: 'Courier New', monospace;
            color: #00ff9d;
            padding: 20px;
        }
        .header { text-align: center; border-bottom: 2px solid #00ff9d; padding: 20px; margin-bottom: 30px; }
        .logo { font-size: 3em; font-weight: bold; text-shadow: 0 0 10px #00ff9d; }
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin: 20px 0; }
        .card { background: rgba(0,255,157,0.05); border: 1px solid rgba(0,255,157,0.3); border-radius: 10px; padding: 20px; }
        .score { font-size: 4em; font-weight: bold; text-align: center; }
        .vuln-item { background: rgba(0,0,0,0.5); margin: 10px 0; padding: 15px; border-left: 4px solid #ff0040; }
        .attack-item { background: rgba(255,0,0,0.1); margin: 10px 0; padding: 15px; border-left: 4px solid #ff6600; }
        .btn { background: linear-gradient(135deg, #00ff9d, #667eea); color: #0a0e27; border: none; padding: 12px 24px; margin: 10px; cursor: pointer; }
        .live { display: inline-block; width: 10px; height: 10px; background: #ff0040; border-radius: 50%; animation: blink 1s infinite; }
        @keyframes blink { 0%,100% { opacity: 1; } 50% { opacity: 0.3; } }
    </style>
</head>
<body>
    <div class="header">
        <div class="logo">🦉 SENTINELFLOW COMPLETE</div>
        <div><span class="live"></span> REAL-TIME SECURITY MONITORING | POWERED BY GRAE-X LABS</div>
    </div>
    
    <div class="grid">
        <div class="card">
            <h3>SECURITY SCORE</h3>
            <div class="score">{{ score }}/100</div>
            <div>Risk: {{ risk_level }} | Urgency: {{ urgency }}</div>
        </div>
        <div class="card">
            <h3>VULNERABILITIES</h3>
            <div>🔴 CRITICAL: {{ critical_count }}</div>
            <div>🟠 HIGH: {{ high_count }}</div>
            <div>🟡 MEDIUM: {{ medium_count }}</div>
        </div>
        <div class="card">
            <h3>ATTACK STATS</h3>
            <div>🎯 Attacks Simulated: {{ attack_count }}</div>
            <div>🛡️ Attacks Blocked: {{ blocked_count }}</div>
            <div>⚠️ Threats Detected: {{ detected_count }}</div>
        </div>
    </div>
    
    <div class="card">
        <h3>🔴 CRITICAL VULNERABILITIES</h3>
        {% for vuln in vulnerabilities[:5] %}
        <div class="vuln-item">
            <strong>{{ vuln.name }}</strong> (CVSS {{ vuln.cvss }})<br>
            📍 {{ vuln.location }}<br>
            🔧 FIX: {{ vuln.fix[:100] }}
        </div>
        {% endfor %}
    </div>
    
    <div class="card">
        <h3>🎯 REAL-TIME ATTACK SIMULATION</h3>
        {% for attack in attacks %}
        <div class="attack-item">
            {{ attack.timestamp.split('T')[1][:8] }} - {{ attack.attack_type }}<br>
            Payload: {{ attack.payload }}<br>
            Status: <span style="color: #00ff9d;">{{ attack.status }}</span>
        </div>
        {% endfor %}
    </div>
    
    <div class="card">
        <h3>🧠 AI SECURITY INSIGHTS</h3>
        <pre style="white-space: pre-wrap;">{{ ai_insights[:500] }}...</pre>
    </div>
    
    <div style="text-align: center;">
        <button class="btn" onclick="location.reload()">🔄 REFRESH</button>
        <button class="btn" onclick="runFullScan()">🚀 RUN FULL SCAN</button>
        <button class="btn" onclick="simulateAttack()">🎯 SIMULATE ATTACK</button>
    </div>
    
    <div class="card" style="text-align: center; margin-top: 20px;">
        <small>Last Scan: {{ timestamp }} | Scan ID: {{ scan_id }}</small>
    </div>
    
    <script>
        function runFullScan() {
            const btn = event.target;
            btn.textContent = '🤖 SCANNING...';
            fetch('/api/full_scan', {method: 'POST'})
                .then(() => { alert('Scan Complete!'); location.reload(); });
        }
        
        function simulateAttack() {
            fetch('/api/simulate_attack', {method: 'POST'})
                .then(() => { alert('Attack simulation complete!'); location.reload(); });
        }
    </script>
</body>
</html>
'''

def load_data():
    try:
        with open('graex_report.json', 'r') as f:
            report = json.load(f)
    except:
        report = {'security_score': 20, 'risk_metrics': {'risk_level': 'CRITICAL', 'urgency': 'IMMEDIATE', 'critical_count': 3, 'high_count': 0, 'medium_count': 1}, 'vulnerabilities': [], 'ai_insights': 'Run scan', 'scan_id': 'N/A'}
    
    try:
        with open('attack_logs.json', 'r') as f:
            attacks = json.load(f)
    except:
        attacks = []
    
    attack_count = len(attacks)
    blocked_count = len([a for a in attacks if a['status'] == 'BLOCKED'])
    detected_count = len([a for a in attacks if a['status'] == 'DETECTED'])
    
    return report, attacks, attack_count, blocked_count, detected_count

@app.route('/')
def dashboard():
    report, attacks, attack_count, blocked_count, detected_count = load_data()
    metrics = report.get('risk_metrics', {})
    
    return render_template_string(HTML_TEMPLATE,
        score=report.get('security_score', 20),
        risk_level=metrics.get('risk_level', 'CRITICAL'),
        urgency=metrics.get('urgency', 'IMMEDIATE'),
        critical_count=metrics.get('critical_count', 3),
        high_count=metrics.get('high_count', 0),
        medium_count=metrics.get('medium_count', 1),
        vulnerabilities=report.get('vulnerabilities', []),
        attacks=attacks[-10:],  # Last 10 attacks
        attack_count=attack_count,
        blocked_count=blocked_count,
        detected_count=detected_count,
        ai_insights=report.get('ai_insights', 'No insights'),
        scan_id=report.get('scan_id', 'N/A'),
        timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')
    )

@app.route('/api/full_scan', methods=['POST'])
def full_scan():
    subprocess.run([sys.executable, '../sentinelflow_complete.py'], cwd='..')
    return jsonify({'status': 'success'})

@app.route('/api/simulate_attack', methods=['POST'])
def simulate_attack():
    subprocess.run([sys.executable, '../sentinelflow_complete.py'], cwd='..')
    return jsonify({'status': 'success'})

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🦉 SentinelFlow Complete - Grae-X Labs")
    print("="*60)
    print("\n Dashboard: http://localhost:5001")
    print(" Features: Attack Simulation, Email/Slack Alerts, CI/CD Ready")
    print("\n" + "="*60 + "\n")
    app.run(debug=True, port=5001, host='0.0.0.0')
