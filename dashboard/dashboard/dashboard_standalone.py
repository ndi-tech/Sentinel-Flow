from flask import Flask, render_template_string, jsonify
import sqlite3
import json
from datetime import datetime

app = Flask(__name__)

DATABASE_PATH = "../sentinelflow.db"  # Go up one level to find the database

def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>SentinelFlow Enterprise - Security Dashboard</title>
    <style>
        body {
            background: linear-gradient(135deg, #0a0e27 0%, #1a0033 100%);
            color: #00ff9d;
            font-family: 'Courier New', monospace;
            padding: 20px;
        }
        .header { text-align: center; border-bottom: 2px solid #00ff9d; padding: 20px; margin-bottom: 30px; }
        .logo { font-size: 2.5em; font-weight: bold; }
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin: 20px 0; }
        .card { background: rgba(0,255,157,0.1); border: 1px solid #00ff9d; border-radius: 10px; padding: 20px; }
        .score { font-size: 3em; font-weight: bold; }
        table { width: 100%; border-collapse: collapse; margin-top: 20px; }
        th, td { padding: 10px; text-align: left; border-bottom: 1px solid #333; }
        .btn { background: #00ff9d; color: #0a0e27; padding: 10px 20px; border: none; cursor: pointer; margin: 10px; font-weight: bold; }
        .btn:hover { transform: scale(1.05); }
        .critical { color: #ff0040; }
        .high { color: #ff6600; }
        .footer { text-align: center; margin-top: 40px; padding: 20px; border-top: 1px solid #00ff9d; }
    </style>
</head>
<body>
    <div class="header">
        <div class="logo">🦉 SENTINELFLOW ENTERPRISE</div>
        <p>Powered by SQLite | Grae-X Labs Security Platform</p>
    </div>
    
    <div class="grid">
        <div class="card">
            <h3>🔐 SECURITY SCORE</h3>
            <div class="score">{{ latest_score }}/100</div>
            <div>Risk Level: <strong class="critical">{{ latest_risk }}</strong></div>
            <div>Critical Issues: <strong>{{ latest_critical }}</strong></div>
        </div>
        
        <div class="card">
            <h3>📊 STATISTICS</h3>
            <div>Total Scans: <strong>{{ total_scans }}</strong></div>
            <div>Average Score: <strong>{{ avg_score }}/100</strong></div>
            <div>Total Critical: <strong>{{ total_critical }}</strong></div>
        </div>
        
        <div class="card">
            <h3>💾 DATABASE INFO</h3>
            <div>Type: SQLite</div>
            <div>File: sentinelflow.db</div>
            <div>Status: ✅ Active</div>
        </div>
    </div>
    
    <div class="card">
        <h3>📈 RECENT SCAN HISTORY</h3>
        <table>
            <thead>
                <tr><th>Date & Time</th><th>Scan ID</th><th>Score</th><th>Critical</th><th>High</th><th>Risk</th></tr>
            </thead>
            <tbody>
                {% for scan in scans %}
                <tr>
                    <td>{{ scan.date }}</td>
                    <td>{{ scan.scan_id }}</td>
                    <td><strong>{{ scan.score }}/100</strong></td>
                    <td class="critical">{{ scan.critical }}</td>
                    <td class="high">{{ scan.high }}</td>
                    <td>{{ scan.risk }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
    
    <div style="text-align: center;">
        <button class="btn" onclick="location.reload()">🔄 REFRESH DASHBOARD</button>
        <button class="btn" onclick="window.location.href='/api/export'">📄 EXPORT REPORT</button>
    </div>
    
    <div class="footer">
        <p>Grae-X Labs SentinelFlow | Enterprise Security Platform | SQLite Persistent Storage</p>
        <p style="font-size: 0.8em;">Last Updated: {{ timestamp }}</p>
    </div>
    
    <script>
        setTimeout(function() {
            location.reload();
        }, 30000);
    </script>
</body>
</html>
'''

@app.route('/')
def dashboard():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get latest scan
    cursor.execute("SELECT * FROM scan_results ORDER BY timestamp DESC LIMIT 1")
    latest = cursor.fetchone()
    
    # Get all scans
    cursor.execute("SELECT * FROM scan_results ORDER BY timestamp DESC LIMIT 20")
    scans = cursor.fetchall()
    
    # Calculate statistics
    cursor.execute("SELECT COUNT(*) FROM scan_results")
    total_scans = cursor.fetchone()[0]
    
    cursor.execute("SELECT AVG(security_score) FROM scan_results")
    avg_score = cursor.fetchone()[0] or 0
    
    cursor.execute("SELECT SUM(critical_count) FROM scan_results")
    total_critical = cursor.fetchone()[0] or 0
    
    conn.close()
    
    scans_data = []
    for scan in scans:
        scans_data.append({
            'date': scan[2][:19] if scan[2] else 'N/A',  # timestamp
            'scan_id': scan[1][:8],  # scan_id
            'score': scan[3],  # security_score
            'critical': scan[5],  # critical_count
            'high': scan[6],  # high_count
            'risk': scan[4]  # risk_level
        })
    
    return render_template_string(HTML_TEMPLATE,
        latest_score=latest[3] if latest else 0,
        latest_risk=latest[4] if latest else 'N/A',
        latest_critical=latest[5] if latest else 0,
        total_scans=total_scans,
        avg_score=int(avg_score),
        total_critical=total_critical,
        scans=scans_data,
        timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    )

@app.route('/api/export')
def export():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM scan_results ORDER BY timestamp DESC")
    scans = cursor.fetchall()
    conn.close()
    
    data = []
    for scan in scans:
        data.append({
            'id': scan[0],
            'scan_id': scan[1],
            'timestamp': scan[2],
            'security_score': scan[3],
            'risk_level': scan[4],
            'critical_count': scan[5],
            'high_count': scan[6],
            'medium_count': scan[7],
            'low_count': scan[8],
            'total_vulnerabilities': scan[9],
            'estimated_fix_hours': scan[10]
        })
    
    return jsonify(data)

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🦉 SentinelFlow Enterprise Dashboard")
    print("="*60)
    print("\n✅ Dashboard: http://localhost:5002")
    print("💾 Database: sentinelflow.db (SQLite)")
    print("📊 Historical data is being tracked!")
    print("\n⚠️  Make sure to run scans first:")
    print("   python sentinelflow_sqlite.py")
    print("\n" + "="*60)
    app.run(debug=True, port=5002, host='0.0.0.0')
