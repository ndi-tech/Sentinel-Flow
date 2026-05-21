from flask import Flask, render_template_string, jsonify
import json
import subprocess
import sys
import os
from datetime import datetime
import platform

app = Flask(__name__)

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>SentinelFlow | Grae-X Labs</title>
    <style>
        body {
            background: linear-gradient(135deg, #0a0a0a 0%, #1a0033 100%);
            font-family: 'Courier New', monospace;
            color: #00ff9d;
            padding: 20px;
        }
        .header {
            text-align: center;
            border-bottom: 2px solid #00ff9d;
            padding: 20px;
            margin-bottom: 30px;
        }
        .logo {
            font-size: 3em;
            font-weight: bold;
            text-shadow: 0 0 10px #00ff9d;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }
        .card {
            background: rgba(0,255,157,0.1);
            border: 1px solid #00ff9d;
            border-radius: 10px;
            padding: 20px;
        }
        .score {
            font-size: 3em;
            font-weight: bold;
            color: #00ff9d;
        }
        .vuln-item {
            background: rgba(0,0,0,0.5);
            margin: 10px 0;
            padding: 15px;
            border-left: 4px solid #ff0040;
            border-radius: 5px;
        }
        .btn {
            background: #00ff9d;
            color: #0a0a0a;
            border: none;
            padding: 10px 20px;
            margin: 10px;
            cursor: pointer;
            font-weight: bold;
        }
        .btn:hover {
            transform: scale(1.05);
            box-shadow: 0 0 10px #00ff9d;
        }
        .footer {
            text-align: center;
            margin-top: 40px;
            padding: 20px;
            border-top: 1px solid #00ff9d;
        }
    </style>
</head>
<body>
    <div class="header">
        <div class="logo">🦉 SENTINELFLOW</div>
        <div>POWERED BY GRAE-X LABS | AI SECURITY PLATFORM</div>
        <div style="font-size: 0.8em;">{{ timestamp }}</div>
    </div>
    
    <div class="stats">
        <div class="card">
            <h3>SECURITY SCORE</h3>
            <div class="score">{{ score }}/100</div>
            <div style="width: 100%; height: 5px; background: #333;">
                <div style="width: {{ score }}%; height: 100%; background: #00ff9d;"></div>
            </div>
        </div>
        <div class="card">
            <h3>VULNERABILITIES</h3>
            <div>🔴 CRITICAL: {{ critical }}</div>
            <div>🟠 HIGH: {{ high }}</div>
            <div>🟡 MEDIUM: {{ medium }}</div>
        </div>
        <div class="card">
            <h3>RISK METRICS</h3>
            <div>Risk Level: {{ risk_level }}</div>
            <div>Fix Time: {{ fix_time }} hours</div>
            <div>CVEs: {{ cves }}</div>
        </div>
    </div>
    
    <div class="card">
        <h2>🔴 DETECTED VULNERABILITIES</h2>
        {% for vuln in vulnerabilities %}
        <div class="vuln-item">
            <strong>{{ vuln.name }}</strong> (CVSS {{ vuln.cvss }}) - {{ vuln.severity }}<br>
            <small>📍 {{ vuln.location }}</small><br>
            <small>{{ vuln.description }}</small><br>
            <small style="color: #00ff9d;">🔧 Fix: {{ vuln.fix }}</small>
        </div>
        {% endfor %}
    </div>
    
    <div class="card">
        <h2>🧠 AI SECURITY INSIGHTS</h2>
        <pre style="white-space: pre-wrap;">{{ ai_insights }}</pre>
    </div>
    
    <div style="text-align: center;">
        <button class="btn" onclick="location.reload()">🔄 REFRESH</button>
        <button class="btn" onclick="runScan()">🚀 RUN SCAN</button>
    </div>
    
    <div class="footer">
        <p>© 2026 Grae-X Labs - Advanced DevSecOps Pipeline</p>
    </div>
    
    <script>
        function runScan() {
            const btn = event.target;
            btn.textContent = '🤖 SCANNING...';
            fetch('/api/scan', {method: 'POST'})
                .then(() => {
                    alert('Scan complete!');
                    location.reload();
                });
        }
    </script>
</body>
</html>
'''

def load_report():
    try:
        with open('advanced_report.json', 'r') as f:
            return json.load(f)
    except:
        return {
            'security_score': 0,
            'summary': {'critical': 0, 'high': 0, 'medium': 0},
            'vulnerabilities': [],
            'risk_assessment': {'risk_level': 'UNKNOWN', 'time_to_fix_hours': 0, 'cves_found': 0},
            'ai_insights': 'Run a scan to get security insights'
        }

@app.route('/')
def dashboard():
    report = load_report()
    return render_template_string(HTML_TEMPLATE,
        score=report.get('security_score', 0),
        critical=report.get('summary', {}).get('critical', 0),
        high=report.get('summary', {}).get('high', 0),
        medium=report.get('summary', {}).get('medium', 0),
        risk_level=report.get('risk_assessment', {}).get('risk_level', 'UNKNOWN'),
        fix_time=report.get('risk_assessment', {}).get('time_to_fix_hours', 0),
        cves=report.get('risk_assessment', {}).get('cves_found', 0),
        vulnerabilities=report.get('vulnerabilities', []),
        ai_insights=report.get('ai_insights', 'No insights available'),
        timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    )

@app.route('/api/scan', methods=['POST'])
def run_scan():
    subprocess.run([sys.executable, '../sentinelflow_advanced.py'], cwd='..')
    return jsonify({'status': 'success'})

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🦉 SentinelFlow - Powered by Grae-X Labs")
    print("="*60)
    print("\n✅ Dashboard: http://localhost:5001")
    print("🚀 Ready to scan!\n")
    app.run(debug=True, port=5001, host='0.0.0.0')
