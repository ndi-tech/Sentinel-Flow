from flask import Flask, render_template_string, jsonify
from database_models import get_session, ScanResult
from datetime import datetime, timedelta
import json

app = Flask(__name__)

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>SentinelFlow Enterprise - Historical Dashboard</title>
    <style>
        body {
            background: linear-gradient(135deg, #0a0e27 0%, #1a0033 100%);
            color: #00ff9d;
            font-family: 'Courier New', monospace;
            padding: 20px;
        }
        .header { text-align: center; border-bottom: 2px solid #00ff9d; padding: 20px; }
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin: 20px 0; }
        .card { background: rgba(0,255,157,0.1); border: 1px solid #00ff9d; border-radius: 10px; padding: 20px; }
        .score { font-size: 3em; font-weight: bold; }
        .trend-up { color: #ff0040; }
        .trend-down { color: #00ff9d; }
        table { width: 100%; border-collapse: collapse; }
        th, td { padding: 10px; text-align: left; border-bottom: 1px solid #333; }
        .btn { background: #00ff9d; color: #0a0e27; padding: 10px 20px; border: none; cursor: pointer; margin: 10px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>🦉 SentinelFlow Enterprise</h1>
        <p>PostgreSQL-Powered Security Dashboard | Historical Data</p>
    </div>
    
    <div class="grid">
        <div class="card">
            <h3>Latest Scan</h3>
            <div class="score">{{ latest_score }}/100</div>
            <div>Risk: {{ latest_risk }}</div>
            <div>Critical: {{ latest_critical }}</div>
            <div>Scan ID: {{ latest_id }}</div>
        </div>
        
        <div class="card">
            <h3>7-Day Trend</h3>
            <div>Average Score: {{ avg_score }}/100</div>
            <div>Total Scans: {{ total_scans }}</div>
            <div>Total Vulns: {{ total_vulns }}</div>
            <div class="{{ trend_class }}">Trend: {{ trend }}</div>
        </div>
        
        <div class="card">
            <h3>Impact Metrics</h3>
            <div>Total Fix Time: {{ total_fix_hours }} hours</div>
            <div>Avg Fix Time: {{ avg_fix_hours }} hours</div>
            <div>Critical Trend: {{ critical_trend }}</div>
        </div>
    </div>
    
    <div class="card">
        <h3>📊 Recent Scan History</h3>
        <table>
            <thead>
                <tr><th>Date</th><th>Scan ID</th><th>Score</th><th>Critical</th><th>High</th><th>Risk</th></tr>
            </thead>
            <tbody>
                {% for scan in scans %}
                <tr>
                    <td>{{ scan.date }}</td>
                    <td>{{ scan.scan_id }}</td>
                    <td>{{ scan.score }}/100</td>
                    <td style="color: #ff0040;">{{ scan.critical }}</td>
                    <td>{{ scan.high }}</td>
                    <td>{{ scan.risk }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
    
    <div style="text-align: center;">
        <button class="btn" onclick="location.reload()">🔄 Refresh</button>
        <button class="btn" onclick="window.location.href='/api/history'">📊 Export History</button>
    </div>
    
    <div class="card" style="margin-top: 20px; text-align: center;">
        <small>Powered by PostgreSQL | Grae-X Labs Enterprise</small>
    </div>
</body>
</html>
'''

def get_latest_scan():
    session = get_session()
    latest = session.query(ScanResult).order_by(ScanResult.timestamp.desc()).first()
    session.close()
    return latest

def get_scan_history(limit=10):
    session = get_session()
    scans = session.query(ScanResult).order_by(ScanResult.timestamp.desc()).limit(limit).all()
    session.close()
    return scans

@app.route('/')
def dashboard():
    latest = get_latest_scan()
    history = get_scan_history(10)
    
    scans_data = []
    for scan in history:
        scans_data.append({
            'date': scan.timestamp.strftime('%Y-%m-%d %H:%M'),
            'scan_id': scan.scan_id[:8],
            'score': scan.security_score,
            'critical': scan.critical_count,
            'high': scan.high_count,
            'risk': scan.risk_level
        })
    
    # Calculate trends
    scores = [s.security_score for s in history if s]
    avg_score = sum(scores) // len(scores) if scores else 0
    
    return render_template_string(HTML_TEMPLATE,
        latest_score=latest.security_score if latest else 0,
        latest_risk=latest.risk_level if latest else 'N/A',
        latest_critical=latest.critical_count if latest else 0,
        latest_id=latest.scan_id[:8] if latest else 'N/A',
        avg_score=avg_score,
        total_scans=len(history),
        total_vulns=sum(s.critical_count for s in history),
        total_fix_hours=sum(s.estimated_fix_hours for s in history),
        avg_fix_hours=sum(s.estimated_fix_hours for s in history) // len(history) if history else 0,
        critical_trend='Increasing' if history and history[0].critical_count > history[-1].critical_count else 'Decreasing',
        trend='Improving' if history and history[0].security_score > history[-1].security_score else 'Needs Work',
        trend_class='trend-up' if history and history[0].security_score < history[-1].security_score else 'trend-down',
        scans=scans_data
    )

@app.route('/api/history')
def export_history():
    history = get_scan_history(50)
    data = [{
        'timestamp': s.timestamp.isoformat(),
        'scan_id': s.scan_id,
        'security_score': s.security_score,
        'critical_count': s.critical_count,
        'vulnerabilities': s.vulnerabilities_json
    } for s in history]
    return jsonify(data)

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🦉 SentinelFlow Enterprise Dashboard")
    print("="*60)
    print("\n✅ Historical dashboard: http://localhost:5002")
    print("📊 PostgreSQL integration active")
    print("📈 Tracking scan history permanently")
    print("\n" + "="*60)
    app.run(debug=True, port=5002, host='0.0.0.0')
