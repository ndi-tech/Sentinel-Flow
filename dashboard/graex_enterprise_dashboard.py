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
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Grae-X Labs | SentinelFlow Enterprise</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            background: linear-gradient(135deg, #0a0e27 0%, #1a0033 100%);
            font-family: 'Courier New', monospace;
            color: #00ff9d;
            padding: 20px;
            min-height: 100vh;
        }
        
        .header {
            text-align: center;
            border-bottom: 2px solid #00ff9d;
            padding: 20px;
            margin-bottom: 30px;
            background: rgba(0, 255, 157, 0.05);
        }
        
        .logo {
            font-size: 3em;
            font-weight: bold;
            text-shadow: 0 0 10px #00ff9d;
        }
        
        .badge {
            display: inline-block;
            background: #00ff9d;
            color: #0a0e27;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.8em;
            margin-top: 10px;
        }
        
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }
        
        .card {
            background: rgba(0, 255, 157, 0.05);
            border: 1px solid rgba(0, 255, 157, 0.3);
            border-radius: 10px;
            padding: 20px;
            transition: all 0.3s;
        }
        
        .card:hover {
            transform: translateY(-5px);
            border-color: #00ff9d;
            box-shadow: 0 0 20px rgba(0, 255, 157, 0.2);
        }
        
        .score {
            font-size: 4em;
            font-weight: bold;
            text-align: center;
            margin: 20px 0;
        }
        
        .progress-bar {
            width: 100%;
            height: 8px;
            background: rgba(255,255,255,0.1);
            border-radius: 4px;
            overflow: hidden;
        }
        
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #00ff9d, #667eea);
            transition: width 0.5s;
        }
        
        .vuln-list {
            max-height: 500px;
            overflow-y: auto;
        }
        
        .vuln-item {
            background: rgba(0, 0, 0, 0.5);
            margin: 10px 0;
            padding: 15px;
            border-left: 4px solid;
            border-radius: 5px;
        }
        
        .severity-CRITICAL { border-left-color: #ff0040; }
        .severity-HIGH { border-left-color: #ff6600; }
        .severity-MEDIUM { border-left-color: #ffcc00; }
        .severity-LOW { border-left-color: #00ff9d; }
        
        .btn {
            background: linear-gradient(135deg, #00ff9d, #667eea);
            color: #0a0e27;
            border: none;
            padding: 12px 24px;
            margin: 10px;
            border-radius: 5px;
            font-family: monospace;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.3s;
        }
        
        .btn:hover {
            transform: scale(1.05);
            box-shadow: 0 0 20px rgba(0, 255, 157, 0.5);
        }
        
        .footer {
            text-align: center;
            padding: 20px;
            border-top: 1px solid rgba(0, 255, 157, 0.2);
            margin-top: 40px;
        }
        
        .live {
            display: inline-block;
            width: 10px;
            height: 10px;
            background: #ff0040;
            border-radius: 50%;
            animation: blink 1s infinite;
            margin-right: 8px;
        }
        
        @keyframes blink {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.3; }
        }
        
        pre {
            white-space: pre-wrap;
            font-family: monospace;
            color: #00ff9d;
            background: rgba(0,0,0,0.3);
            padding: 15px;
            border-radius: 10px;
        }
    </style>
</head>
<body>
    <div class="header">
        <div class="logo">🦉 SENTINELFLOW</div>
        <div><span class="live"></span> POWERED BY GRAE-X LABS</div>
        <div class="badge">ENTERPRISE SECURITY PLATFORM</div>
    </div>
    
    <div class="grid">
        <div class="card">
            <h3>SECURITY SCORE</h3>
            <div class="score">{{ score }}/100</div>
            <div class="progress-bar">
                <div class="progress-fill" style="width: {{ score }}%"></div>
            </div>
            <div style="margin-top: 10px;">Risk Level: <strong>{{ risk_level }}</strong></div>
            <div>Urgency: <strong>{{ urgency }}</strong></div>
        </div>
        
        <div class="card">
            <h3>VULNERABILITY SUMMARY</h3>
            <div>🔴 CRITICAL: {{ critical_count }}</div>
            <div>🟠 HIGH: {{ high_count }}</div>
            <div>🟡 MEDIUM: {{ medium_count }}</div>
            <div>🔵 LOW: {{ low_count }}</div>
        </div>
        
        <div class="card">
            <h3>IMPACT METRICS</h3>
            <div>Fix Time: {{ fix_time }} hours</div>
            <div>Risk Score: {{ risk_score }}</div>
            <div>CVEs Found: {{ cves }}</div>
            <div>Scan ID: {{ scan_id }}</div>
        </div>
    </div>
    
    <div class="card">
        <h3>🔴 DETECTED VULNERABILITIES</h3>
        <div class="vuln-list">
            {% for vuln in vulnerabilities %}
            <div class="vuln-item severity-{{ vuln.severity }}">
                <strong>{{ vuln.name }}</strong> (CVSS {{ vuln.cvss }}) - {{ vuln.severity }}<br>
                <small>📍 {{ vuln.location }}</small><br>
                <small>{{ vuln.description }}</small><br>
                <small style="color: #00ff9d;">🔧 FIX: {{ vuln.fix }}</small>
            </div>
            {% endfor %}
        </div>
    </div>
    
    <div class="card">
        <h3>🧠 AI SECURITY INSIGHTS</h3>
        <pre>{{ ai_insights }}</pre>
    </div>
    
    <div style="text-align: center;">
        <button class="btn" onclick="location.reload()">🔄 REFRESH</button>
        <button class="btn" onclick="runScan()">🚀 RUN SCAN</button>
    </div>
    
    <div class="footer">
        <p>© 2026 Grae-X Labs | Advanced DevSecOps Pipeline</p>
        <p style="font-size: 0.8em;">Last Scan: {{ timestamp }}</p>
    </div>
    
    <script>
        function runScan() {
            const btn = event.target;
            btn.textContent = '🤖 SCANNING...';
            btn.disabled = true;
            
            fetch('/api/scan', {method: 'POST'})
                .then(response => response.json())
                .then(data => {
                    alert('Scan Complete!');
                    location.reload();
                })
                .catch(error => {
                    alert('Error: ' + error);
                    btn.textContent = '🚀 RUN SCAN';
                    btn.disabled = false;
                });
        }
    </script>
</body>
</html>
'''

def load_report():
    try:
        with open('graex_report.json', 'r') as f:
            return json.load(f)
    except:
        return {
            'security_score': 20,
            'scan_id': 'INIT-001',
            'risk_metrics': {
                'risk_level': 'CRITICAL',
                'urgency': 'IMMEDIATE',
                'critical_count': 3,
                'high_count': 0,
                'medium_count': 1,
                'estimated_fix_hours': 13,
                'risk_score': 100,
                'cve_equivalent': 6
            },
            'vulnerabilities': [],
            'ai_insights': 'Run a scan to get AI security insights'
        }

@app.route('/')
def dashboard():
    report = load_report()
    metrics = report.get('risk_metrics', {})
    
    return render_template_string(HTML_TEMPLATE,
        score=report.get('security_score', 20),
        risk_level=metrics.get('risk_level', 'CRITICAL'),
        urgency=metrics.get('urgency', 'IMMEDIATE'),
        critical_count=metrics.get('critical_count', 3),
        high_count=metrics.get('high_count', 0),
        medium_count=metrics.get('medium_count', 1),
        low_count=0,
        fix_time=metrics.get('estimated_fix_hours', 13),
        risk_score=metrics.get('risk_score', 100),
        cves=metrics.get('cve_equivalent', 6),
        scan_id=report.get('scan_id', 'N/A'),
        vulnerabilities=report.get('vulnerabilities', []),
        ai_insights=report.get('ai_insights', 'No insights'),
        timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')
    )

@app.route('/api/scan', methods=['POST'])
def run_scan():
    result = subprocess.run([sys.executable, '../sentinelflow_graex.py'], 
                          capture_output=True, text=True, cwd='..')
    return jsonify({'status': 'success', 'output': result.stdout})

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🦉 SentinelFlow Enterprise - Grae-X Labs")
    print("="*60)
    print("\n Dashboard: http://localhost:5001")
    print(" Features: AI Security Scanning")
    print(" Status: Ready")
    print("\n" + "="*60 + "\n")
    app.run(debug=True, port=5001, host='0.0.0.0')
