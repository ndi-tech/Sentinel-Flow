from flask import Flask, jsonify, render_template_string
import json
import os
import sys
from datetime import datetime
import subprocess

app = Flask(__name__)

# HTML template
TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>SentinelFlow Security Dashboard</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            min-height: 100vh;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        .header {
            text-align: center;
            color: white;
            margin-bottom: 30px;
        }
        .header h1 {
            font-size: 3em;
            margin: 0;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }
        .score-card {
            background: white;
            border-radius: 15px;
            padding: 25px;
            margin: 20px;
            text-align: center;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            transition: transform 0.3s;
        }
        .score-card:hover {
            transform: translateY(-5px);
        }
        .score {
            font-size: 4em;
            font-weight: bold;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
        }
        .critical {
            color: #dc2626;
        }
        .vuln-card {
            background: white;
            border-radius: 15px;
            padding: 25px;
            margin: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        .vuln-item {
            border-left: 4px solid #dc2626;
            padding: 15px;
            margin: 10px 0;
            border-radius: 8px;
            transition: all 0.3s;
        }
        .vuln-item:hover {
            transform: translateX(5px);
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        .severity-CRITICAL { border-left-color: #dc2626; background: #fef2f2; }
        .severity-HIGH { border-left-color: #f59e0b; background: #fffbeb; }
        .severity-MEDIUM { border-left-color: #eab308; background: #fefce8; }
        .button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            cursor: pointer;
            margin: 10px;
            font-size: 1em;
            transition: all 0.3s;
        }
        .button:hover {
            transform: scale(1.05);
            box-shadow: 0 5px 15px rgba(0,0,0,0.2);
        }
        .timestamp {
            text-align: center;
            color: white;
            margin-top: 20px;
            font-size: 0.9em;
        }
        .loading {
            display: inline-block;
            width: 20px;
            height: 20px;
            border: 3px solid rgba(255,255,255,0.3);
            border-radius: 50%;
            border-top-color: white;
            animation: spin 1s ease-in-out infinite;
        }
        @keyframes spin {
            to { transform: rotate(360deg); }
        }
        .badge {
            display: inline-block;
            padding: 5px 10px;
            border-radius: 20px;
            font-size: 0.8em;
            font-weight: bold;
            margin-left: 10px;
        }
        .badge-critical { background: #dc2626; color: white; }
        .badge-high { background: #f59e0b; color: white; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🦉 SentinelFlow</h1>
            <p>AI-Powered Security Dashboard | DevSecOps Pipeline</p>
        </div>
        
        <div class="score-card">
            <h2>Security Posture Score</h2>
            <div class="score">{{ score }}/100</div>
            <div style="width: 100%; background: #e5e7eb; border-radius: 10px; margin-top: 10px;">
                <div style="width: {{ score }}%; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); height: 10px; border-radius: 10px;"></div>
            </div>
            <p style="margin-top: 10px;">
                🔴 {{ critical_count }} Critical Vulnerabilities
                <span class="badge badge-critical">IMMEDIATE ACTION REQUIRED</span>
            </p>
        </div>
        
        <div class="vuln-card">
            <h2>🔴 Detected Vulnerabilities</h2>
            {% for vuln in vulnerabilities %}
            <div class="vuln-item severity-{{ vuln.severity }}">
                <strong>{{ vuln.name }}</strong> 
                <span class="badge badge-{{ vuln.severity|lower }}">{{ vuln.severity }}</span>
                <span style="float: right;">CVSS: {{ vuln.cvss }}</span><br>
                <small>📍 {{ vuln.location }}</small><br>
                <small>{{ vuln.description }}</small>
            </div>
            {% endfor %}
        </div>
        
        <div class="vuln-card">
            <h2>🧠 AI Remediation Recommendations</h2>
            <div class="vuln-item severity-CRITICAL">
                <strong>SQL Injection Fix</strong><br>
                <code>cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))</code>
            </div>
            <div class="vuln-item severity-CRITICAL">
                <strong>Command Injection Fix</strong><br>
                <code>subprocess.run(['ping', '-c', '1', host])</code>
            </div>
            <div class="vuln-item severity-HIGH">
                <strong>Hardcoded Credentials Fix</strong><br>
                <code>password = os.getenv('DB_PASSWORD')</code>
            </div>
        </div>
        
        <div style="text-align: center;">
            <button class="button" onclick="refreshDashboard()">🔄 Refresh Dashboard</button>
            <button class="button" id="scanBtn" onclick="runNewScan()">🚀 Run Full Security Scan</button>
        </div>
        
        <div class="timestamp">
            📊 Last security assessment: {{ timestamp }}
        </div>
    </div>
    
    <script>
        function refreshDashboard() {
            location.reload();
        }
        
        function runNewScan() {
            const btn = document.getElementById('scanBtn');
            const originalText = btn.innerHTML;
            btn.innerHTML = '<div class="loading"></div> Scanning in progress...';
            btn.disabled = true;
            
            fetch('/api/scan', {method: 'POST'})
                .then(response => response.json())
                .then(data => {
                    if(data.status === 'success') {
                        alert('✅ Security scan completed! Dashboard will now refresh.');
                        setTimeout(() => {
                            location.reload();
                        }, 1000);
                    } else {
                        alert('❌ Scan failed: ' + (data.error || 'Unknown error'));
                        btn.innerHTML = originalText;
                        btn.disabled = false;
                    }
                })
                .catch(error => {
                    alert('❌ Error running scan: ' + error);
                    btn.innerHTML = originalText;
                    btn.disabled = false;
                });
        }
        
        // Auto-refresh every 60 seconds
        setInterval(() => {
            fetch('/api/status')
                .then(response => response.json())
                .then(data => {
                    if(data.updated) {
                        location.reload();
                    }
                });
        }, 60000);
    </script>
</body>
</html>
'''

def load_results():
    """Load scan results from JSON file"""
    # Try multiple possible paths
    possible_paths = [
        'dashboard/scan_results.json',
        'scan_results.json',
        '../dashboard/scan_results.json',
        '../scan_results.json'
    ]
    
    for path in possible_paths:
        try:
            with open(path, 'r') as f:
                return json.load(f)
        except:
            continue
    
    # Return default data if no scan exists
    return {
        'security_score': 35,
        'critical_count': 2,
        'vulnerabilities': [
            {'name': 'SQL Injection', 'severity': 'CRITICAL', 'cvss': 9.8, 
             'location': 'app.py:25-30', 'description': 'SQL injection in login endpoint - Allows database compromise'},
            {'name': 'Command Injection', 'severity': 'CRITICAL', 'cvss': 9.0, 
             'location': 'app.py:35-37', 'description': 'Command injection in ping endpoint - Remote code execution'},
            {'name': 'Hardcoded Password', 'severity': 'HIGH', 'cvss': 7.5, 
             'location': 'app.py:15', 'description': 'Hardcoded credentials in source code'}
        ]
    }

@app.route('/')
def dashboard():
    data = load_results()
    return render_template_string(TEMPLATE,
        score=data.get('security_score', 35),
        critical_count=data.get('critical_count', 2),
        vulnerabilities=data.get('vulnerabilities', []),
        timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    )

@app.route('/api/scan', methods=['POST'])
def run_scan():
    """Trigger a new security scan"""
    try:
        # Get the correct path to the engine
        engine_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'sentinelflow_engine.py')
        
        if not os.path.exists(engine_path):
            # Try current directory
            engine_path = 'sentinelflow_engine.py'
        
        if os.path.exists(engine_path):
            result = subprocess.run(
                [sys.executable, engine_path],
                capture_output=True,
                text=True,
                cwd=os.path.dirname(engine_path) or '.'
            )
            print(f"Scan output: {result.stdout}")
            return jsonify({'status': 'success', 'output': result.stdout})
        else:
            return jsonify({'status': 'error', 'error': f'Engine not found at {engine_path}'})
    except Exception as e:
        return jsonify({'status': 'error', 'error': str(e)})

@app.route('/api/status')
def status():
    """Check if results were updated"""
    try:
        with open('dashboard/scan_results.json', 'r') as f:
            data = json.load(f)
            return jsonify({'updated': True, 'timestamp': data.get('timestamp')})
    except:
        return jsonify({'updated': False})

if __name__ == '__main__':
    print("\n" + "="*50)
    print("🦉 SentinelFlow Dashboard Starting...")
    print("="*50)
    print("\n✅ Dashboard running at: http://localhost:5001")
    print("🎨 Features:")
    print("   • Real-time security score")
    print("   • Vulnerability detection")
    print("   • AI remediation suggestions")
    print("   • One-click security scanning")
    print("\n⚠️  Press Ctrl+C to stop the dashboard")
    print("="*50 + "\n")
    app.run(debug=True, port=5001, host='0.0.0.0')
