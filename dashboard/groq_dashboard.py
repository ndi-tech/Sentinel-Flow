from flask import Flask, render_template_string, jsonify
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
    <title>SentinelFlow - Groq AI Security Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            padding: 20px;
            min-height: 100vh;
        }
        .container { max-width: 1400px; margin: 0 auto; }
        
        .header {
            text-align: center;
            margin-bottom: 30px;
            padding: 20px;
            background: rgba(255,255,255,0.1);
            border-radius: 20px;
            backdrop-filter: blur(10px);
        }
        .header h1 { font-size: 3em; color: #00ff9d; }
        .badge-free {
            background: #10b981;
            display: inline-block;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.8em;
            margin-left: 10px;
            color: white;
        }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .stat-card {
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            border-radius: 15px;
            padding: 20px;
            border: 1px solid rgba(255,255,255,0.2);
            transition: transform 0.3s;
        }
        .stat-card:hover { transform: translateY(-5px); }
        
        .score { font-size: 3.5em; font-weight: bold; color: #00ff9d; }
        .vuln-card {
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            border-radius: 15px;
            padding: 20px;
            margin-bottom: 20px;
        }
        
        .vuln-item {
            background: rgba(0,0,0,0.3);
            margin: 10px 0;
            padding: 15px;
            border-radius: 10px;
            border-left: 4px solid;
        }
        .severity-CRITICAL { border-left-color: #ef4444; }
        .severity-HIGH { border-left-color: #f59e0b; }
        
        .ai-box {
            background: linear-gradient(135deg, rgba(139, 92, 246, 0.2), rgba(59, 130, 246, 0.2));
            border: 1px solid #8b5cf6;
            padding: 20px;
            border-radius: 15px;
            margin-top: 20px;
        }
        
        .btn {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 10px;
            cursor: pointer;
            font-size: 1em;
            margin: 10px;
            transition: all 0.3s;
        }
        .btn:hover { transform: scale(1.05); box-shadow: 0 5px 15px rgba(0,0,0,0.3); }
        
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
    <div class="container">
        <div class="header">
            <h1>🦉 SentinelFlow <span class="badge-free">Powered by Groq AI (FREE)</span></h1>
            <p>Real-time Security Intelligence | 14,400 requests/day free tier</p>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <h3>Security Posture</h3>
                <div class="score">{{ score }}/100</div>
                <div style="width: 100%; height: 8px; background: rgba(255,255,255,0.2); border-radius: 4px; margin-top: 10px;">
                    <div style="width: {{ score }}%; height: 100%; background: #00ff9d; border-radius: 4px;"></div>
                </div>
            </div>
            <div class="stat-card">
                <h3>Vulnerability Summary</h3>
                <p>🔴 Critical: {{ critical_count }}</p>
                <p>🟠 High: {{ high_count }}</p>
                <p>🟡 Medium: {{ medium_count }}</p>
            </div>
            <div class="stat-card">
                <h3>AI Provider</h3>
                <p>🤖 Groq Mixtral 8x7B</p>
                <p>⚡ Lightning Fast</p>
                <p>💸 100% FREE</p>
            </div>
        </div>
        
        <div class="vuln-card">
            <h2>🔴 Detected Vulnerabilities</h2>
            {% for vuln in vulnerabilities %}
            <div class="vuln-item severity-{{ vuln.severity }}">
                <strong>{{ vuln.name }}</strong> (CVSS {{ vuln.cvss }}) - {{ vuln.severity }}<br>
                <small>📍 {{ vuln.location }}</small><br>
                <small>{{ vuln.description }}</small><br>
                <small>🔧 Fix: {{ vuln.fix }}</small>
            </div>
            {% endfor %}
        </div>
        
        {% if ai_insights %}
        <div class="ai-box">
            <h2>🧠 Groq AI Security Analysis</h2>
            <pre>{{ ai_insights }}</pre>
        </div>
        {% endif %}
        
        <div style="text-align: center; margin-top: 20px;">
            <button class="btn" onclick="location.reload()">🔄 Refresh</button>
            <button class="btn" onclick="runScan()">🚀 Run New Scan with AI</button>
        </div>
        
        <div class="vuln-card" style="text-align: center; margin-top: 20px;">
            <small>Last scan: {{ timestamp }} | Powered by Groq Cloud (FREE Tier)</small>
        </div>
    </div>
    
    <script>
        function runScan() {
            const btn = event.target;
            btn.textContent = '🤖 AI Scanning...';
            btn.disabled = true;
            
            fetch('/api/scan', {method: 'POST'})
                .then(response => response.json())
                .then(data => {
                    alert('✅ AI scan complete!');
                    location.reload();
                })
                .catch(error => {
                    alert('Error: ' + error);
                    btn.textContent = '🚀 Run New Scan with AI';
                    btn.disabled = false;
                });
        }
    </script>
</body>
</html>
'''

def load_results():
    try:
        with open('scan_results.json', 'r') as f:
            return json.load(f)
    except:
        return {
            'security_score': 40,
            'critical_count': 2,
            'high_count': 1,
            'medium_count': 0,
            'vulnerabilities': [],
            'ai_insights': 'Click "Run New Scan" to get AI analysis',
            'timestamp': datetime.now().isoformat()
        }

@app.route('/')
def dashboard():
    data = load_results()
    return render_template_string(HTML_TEMPLATE,
        score=data.get('security_score', 40),
        critical_count=data.get('critical_count', 2),
        high_count=data.get('high_count', 1),
        medium_count=data.get('medium_count', 0),
        vulnerabilities=data.get('vulnerabilities', []),
        ai_insights=data.get('ai_insights', ''),
        timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    )

@app.route('/api/scan', methods=['POST'])
def run_scan():
    result = subprocess.run([sys.executable, '../sentinelflow_groq.py'], 
                          capture_output=True, text=True, cwd='..')
    return jsonify({'status': 'success', 'output': result.stdout})

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🦉 SentinelFlow with Groq AI - Dashboard")
    print("="*60)
    print("\n✅ Dashboard: http://localhost:5001")
    print("🤖 AI Provider: Groq (FREE - 14,400 requests/day)")
    print("\n" + "="*60 + "\n")
    app.run(debug=True, port=5001, host='0.0.0.0')
EOFcat > dashboard/groq_dashboard.py << 'EOF'
from flask import Flask, render_template_string, jsonify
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
    <title>SentinelFlow - Groq AI Security Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            padding: 20px;
            min-height: 100vh;
        }
        .container { max-width: 1400px; margin: 0 auto; }
        
        .header {
            text-align: center;
            margin-bottom: 30px;
            padding: 20px;
            background: rgba(255,255,255,0.1);
            border-radius: 20px;
            backdrop-filter: blur(10px);
        }
        .header h1 { font-size: 3em; color: #00ff9d; }
        .badge-free {
            background: #10b981;
            display: inline-block;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.8em;
            margin-left: 10px;
            color: white;
        }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .stat-card {
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            border-radius: 15px;
            padding: 20px;
            border: 1px solid rgba(255,255,255,0.2);
            transition: transform 0.3s;
        }
        .stat-card:hover { transform: translateY(-5px); }
        
        .score { font-size: 3.5em; font-weight: bold; color: #00ff9d; }
        .vuln-card {
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            border-radius: 15px;
            padding: 20px;
            margin-bottom: 20px;
        }
        
        .vuln-item {
            background: rgba(0,0,0,0.3);
            margin: 10px 0;
            padding: 15px;
            border-radius: 10px;
            border-left: 4px solid;
        }
        .severity-CRITICAL { border-left-color: #ef4444; }
        .severity-HIGH { border-left-color: #f59e0b; }
        
        .ai-box {
            background: linear-gradient(135deg, rgba(139, 92, 246, 0.2), rgba(59, 130, 246, 0.2));
            border: 1px solid #8b5cf6;
            padding: 20px;
            border-radius: 15px;
            margin-top: 20px;
        }
        
        .btn {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 10px;
            cursor: pointer;
            font-size: 1em;
            margin: 10px;
            transition: all 0.3s;
        }
        .btn:hover { transform: scale(1.05); box-shadow: 0 5px 15px rgba(0,0,0,0.3); }
        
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
    <div class="container">
        <div class="header">
            <h1>🦉 SentinelFlow <span class="badge-free">Powered by Groq AI (FREE)</span></h1>
            <p>Real-time Security Intelligence | 14,400 requests/day free tier</p>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <h3>Security Posture</h3>
                <div class="score">{{ score }}/100</div>
                <div style="width: 100%; height: 8px; background: rgba(255,255,255,0.2); border-radius: 4px; margin-top: 10px;">
                    <div style="width: {{ score }}%; height: 100%; background: #00ff9d; border-radius: 4px;"></div>
                </div>
            </div>
            <div class="stat-card">
                <h3>Vulnerability Summary</h3>
                <p>🔴 Critical: {{ critical_count }}</p>
                <p>🟠 High: {{ high_count }}</p>
                <p>🟡 Medium: {{ medium_count }}</p>
            </div>
            <div class="stat-card">
                <h3>AI Provider</h3>
                <p>🤖 Groq Mixtral 8x7B</p>
                <p>⚡ Lightning Fast</p>
                <p>💸 100% FREE</p>
            </div>
        </div>
        
        <div class="vuln-card">
            <h2>🔴 Detected Vulnerabilities</h2>
            {% for vuln in vulnerabilities %}
            <div class="vuln-item severity-{{ vuln.severity }}">
                <strong>{{ vuln.name }}</strong> (CVSS {{ vuln.cvss }}) - {{ vuln.severity }}<br>
                <small>📍 {{ vuln.location }}</small><br>
                <small>{{ vuln.description }}</small><br>
                <small>🔧 Fix: {{ vuln.fix }}</small>
            </div>
            {% endfor %}
        </div>
        
        {% if ai_insights %}
        <div class="ai-box">
            <h2>🧠 Groq AI Security Analysis</h2>
            <pre>{{ ai_insights }}</pre>
        </div>
        {% endif %}
        
        <div style="text-align: center; margin-top: 20px;">
            <button class="btn" onclick="location.reload()">🔄 Refresh</button>
            <button class="btn" onclick="runScan()">🚀 Run New Scan with AI</button>
        </div>
        
        <div class="vuln-card" style="text-align: center; margin-top: 20px;">
            <small>Last scan: {{ timestamp }} | Powered by Groq Cloud (FREE Tier)</small>
        </div>
    </div>
    
    <script>
        function runScan() {
            const btn = event.target;
            btn.textContent = '🤖 AI Scanning...';
            btn.disabled = true;
            
            fetch('/api/scan', {method: 'POST'})
                .then(response => response.json())
                .then(data => {
                    alert('✅ AI scan complete!');
                    location.reload();
                })
                .catch(error => {
                    alert('Error: ' + error);
                    btn.textContent = '🚀 Run New Scan with AI';
                    btn.disabled = false;
                });
        }
    </script>
</body>
</html>
'''

def load_results():
    try:
        with open('scan_results.json', 'r') as f:
            return json.load(f)
    except:
        return {
            'security_score': 40,
            'critical_count': 2,
            'high_count': 1,
            'medium_count': 0,
            'vulnerabilities': [],
            'ai_insights': 'Click "Run New Scan" to get AI analysis',
            'timestamp': datetime.now().isoformat()
        }

@app.route('/')
def dashboard():
    data = load_results()
    return render_template_string(HTML_TEMPLATE,
        score=data.get('security_score', 40),
        critical_count=data.get('critical_count', 2),
        high_count=data.get('high_count', 1),
        medium_count=data.get('medium_count', 0),
        vulnerabilities=data.get('vulnerabilities', []),
        ai_insights=data.get('ai_insights', ''),
        timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    )

@app.route('/api/scan', methods=['POST'])
def run_scan():
    result = subprocess.run([sys.executable, '../sentinelflow_groq.py'], 
                          capture_output=True, text=True, cwd='..')
    return jsonify({'status': 'success', 'output': result.stdout})

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🦉 SentinelFlow with Groq AI - Dashboard")
    print("="*60)
    print("\n✅ Dashboard: http://localhost:5001")
    print("🤖 AI Provider: Groq (FREE - 14,400 requests/day)")
    print("\n" + "="*60 + "\n")
    app.run(debug=True, port=5001, host='0.0.0.0')
