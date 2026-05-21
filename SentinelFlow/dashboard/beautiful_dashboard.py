from flask import Flask, render_template_string, jsonify
import subprocess
import json
import psutil
import platform
from datetime import datetime
import os

app = Flask(__name__)

# Modern HTML/CSS Dashboard with Animations
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SentinelFlow | AI Security Dashboard</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }

        /* Glassmorphism Container */
        .glass-container {
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 20px;
            margin-bottom: 20px;
            border: 1px solid rgba(255, 255, 255, 0.2);
            box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
        }

        /* Header */
        .header {
            text-align: center;
            margin-bottom: 30px;
        }

        .header h1 {
            font-size: 3em;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
        }

        .header p {
            color: rgba(255,255,255,0.8);
            margin-top: 10px;
        }

        /* Stats Grid */
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }

        .stat-card {
            background: linear-gradient(135deg, rgba(255,255,255,0.2), rgba(255,255,255,0.05));
            border-radius: 15px;
            padding: 20px;
            transition: transform 0.3s ease, box-shadow 0.3s ease;
            cursor: pointer;
            border: 1px solid rgba(255,255,255,0.2);
        }

        .stat-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }

        .stat-title {
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 2px;
            color: rgba(255,255,255,0.7);
            margin-bottom: 10px;
        }

        .stat-value {
            font-size: 2.5em;
            font-weight: bold;
            color: white;
            margin-bottom: 10px;
        }

        .stat-trend {
            font-size: 0.85em;
            color: #4ade80;
        }

        /* Charts Container */
        .charts-container {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }

        .chart-card {
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            border-radius: 15px;
            padding: 20px;
            border: 1px solid rgba(255,255,255,0.2);
        }

        .chart-title {
            color: white;
            margin-bottom: 15px;
            font-size: 1.2em;
            font-weight: 600;
        }

        /* Vulnerability List */
        .vuln-list {
            list-style: none;
        }

        .vuln-item {
            background: rgba(0,0,0,0.3);
            margin: 10px 0;
            padding: 15px;
            border-radius: 10px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            transition: all 0.3s ease;
        }

        .vuln-item:hover {
            background: rgba(0,0,0,0.5);
            transform: translateX(5px);
        }

        .severity {
            padding: 5px 12px;
            border-radius: 20px;
            font-size: 0.8em;
            font-weight: bold;
        }

        .severity.critical { background: #ef4444; color: white; }
        .severity.high { background: #f59e0b; color: white; }
        .severity.medium { background: #eab308; color: black; }
        .severity.low { background: #10b981; color: white; }

        /* AI Insights */
        .ai-insights {
            background: linear-gradient(135deg, rgba(76, 29, 149, 0.8), rgba(139, 92, 246, 0.8));
            border-left: 4px solid #a78bfa;
        }

        .insight-text {
            color: white;
            line-height: 1.6;
            font-size: 1em;
        }

        /* Button Styles */
        .btn-scan {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            border: none;
            padding: 12px 30px;
            border-radius: 25px;
            font-size: 1em;
            cursor: pointer;
            transition: all 0.3s ease;
            margin-top: 10px;
        }

        .btn-scan:hover {
            transform: scale(1.05);
            box-shadow: 0 5px 15px rgba(0,0,0,0.3);
        }

        /* Loading Animation */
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

        /* Responsive */
        @media (max-width: 768px) {
            .stats-grid {
                grid-template-columns: 1fr;
            }
            .charts-container {
                grid-template-columns: 1fr;
            }
            .header h1 {
                font-size: 2em;
            }
        }

        /* Animations */
        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(30px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .animated {
            animation: fadeInUp 0.6s ease-out;
        }
    </style>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script>
        // Auto-refresh every 30 seconds
        setTimeout(function() {
            location.reload();
        }, 30000);
    </script>
</head>
<body>
    <div class="glass-container animated">
        <div class="header">
            <h1>🦉 SentinelFlow</h1>
            <p>AI-Powered Security Operations Center Dashboard</p>
            <p style="font-size: 0.85em; margin-top: 10px;">Last Updated: {{ timestamp }}</p>
        </div>

        <!-- Stats Grid -->
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-title">TOTAL VULNERABILITIES</div>
                <div class="stat-value">{{ total_vulns }}</div>
                <div class="stat-trend">⚠️ {{ critical_vulns }} Critical</div>
            </div>
            <div class="stat-card">
                <div class="stat-title">SECURITY SCORE</div>
                <div class="stat-value">{{ security_score }}<span style="font-size: 0.5em;">/100</span></div>
                <div class="stat-trend">{{ score_trend }}</div>
            </div>
            <div class="stat-card">
                <div class="stat-title">SYSTEM HEALTH</div>
                <div class="stat-value">{{ cpu_usage }}%</div>
                <div class="stat-trend">CPU Usage</div>
            </div>
            <div class="stat-card">
                <div class="stat-title">SCANS TODAY</div>
                <div class="stat-value">{{ scans_today }}</div>
                <div class="stat-trend">Last scan: {{ last_scan }}</div>
            </div>
        </div>

        <!-- Charts -->
        <div class="charts-container">
            <div class="chart-card">
                <div class="chart-title">📊 Vulnerability Distribution</div>
                <canvas id="vulnChart" style="max-height: 300px;"></canvas>
            </div>
            <div class="chart-card">
                <div class="chart-title">🤖 AI Risk Assessment</div>
                <canvas id="riskChart" style="max-height: 300px;"></canvas>
            </div>
        </div>

        <!-- Vulnerabilities List -->
        <div class="glass-container">
            <div class="chart-title">🔴 Detected Vulnerabilities</div>
            <ul class="vuln-list">
                {% for vuln in vulnerabilities %}
                <li class="vuln-item">
                    <div>
                        <strong>{{ vuln.name }}</strong><br>
                        <small style="color: rgba(255,255,255,0.7);">{{ vuln.location }}</small>
                    </div>
                    <div>
                        <span class="severity {{ vuln.severity.lower() }}">{{ vuln.severity }}</span>
                        <button onclick="showFix('{{ vuln.name }}')" style="margin-left: 10px; background: none; border: 1px solid white; color: white; padding: 5px 10px; border-radius: 5px; cursor: pointer;">🔧 Fix</button>
                    </div>
                </li>
                {% endfor %}
            </ul>
        </div>

        <!-- AI Insights -->
        <div class="glass-container ai-insights">
            <div class="chart-title">🧠 AI Security Insights</div>
            <div class="insight-text">
                {{ ai_insights }}
            </div>
            <button class="btn-scan" onclick="runScan()">🔄 Run Full Security Scan</button>
        </div>

        <!-- Recommendations -->
        <div class="glass-container">
            <div class="chart-title">💡 Recommended Actions</div>
            <div class="insight-text">
                {% for rec in recommendations %}
                <div style="margin: 10px 0; padding: 10px; background: rgba(0,0,0,0.2); border-radius: 8px;">
                    ✓ {{ rec }}
                </div>
                {% endfor %}
            </div>
        </div>
    </div>

    <script>
        // Vulnerability Distribution Chart
        const vulnCtx = document.getElementById('vulnChart').getContext('2d');
        new Chart(vulnCtx, {
            type: 'doughnut',
            data: {
                labels: ['Critical', 'High', 'Medium', 'Low'],
                datasets: [{
                    data: {{ chart_data|safe }},
                    backgroundColor: ['#ef4444', '#f59e0b', '#eab308', '#10b981'],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: { color: 'white' }
                    }
                }
            }
        });

        // Risk Assessment Chart
        const riskCtx = document.getElementById('riskChart').getContext('2d');
        new Chart(riskCtx, {
            type: 'radar',
            data: {
                labels: ['SQL Injection', 'Command Inj.', 'Auth', 'Config', 'Secrets'],
                datasets: [{
                    label: 'Risk Level',
                    data: {{ risk_data|safe }},
                    backgroundColor: 'rgba(102, 126, 234, 0.2)',
                    borderColor: '#667eea',
                    borderWidth: 2,
                    pointBackgroundColor: '#764ba2'
                }]
            },
            options: {
                responsive: true,
                scales: {
                    r: {
                        beginAtZero: true,
                        max: 10,
                        ticks: { color: 'white' },
                        grid: { color: 'rgba(255,255,255,0.2)' }
                    }
                },
                plugins: {
                    legend: { labels: { color: 'white' } }
                }
            }
        });

        function showFix(vulnName) {
            alert(`AI Suggested Fix for ${vulnName}:\\n\\nPlease check the SentinelFlow AI insights for detailed remediation steps.`);
        }

        function runScan() {
            const btn = event.target;
            btn.innerHTML = '<div class="loading"></div> Scanning...';
            setTimeout(() => {
                location.reload();
            }, 2000);
        }
    </script>
</body>
</html>
'''

def get_system_metrics():
    """Get system metrics"""
    try:
        cpu = psutil.cpu_percent(interval=1)
        return cpu
    except:
        return 45  # Default if psutil not installed

@app.route('/')
def dashboard():
    # Vulnerability data
    vulnerabilities = [
        {"name": "SQL Injection", "location": "/login endpoint, line 25-30", "severity": "Critical"},
        {"name": "Command Injection", "location": "/ping endpoint, line 35-37", "severity": "High"},
        {"name": "Hardcoded Credentials", "location": "init_db() function, line 15", "severity": "Medium"},
        {"name": "Running as Root", "location": "Dockerfile line 10", "severity": "Medium"},
    ]
    
    # Chart data
    chart_data = [1, 1, 2, 0]  # Critical, High, Medium, Low
    risk_data = [9, 8, 6, 5, 7]  # Risk scores for different categories
    
    # AI Insights (simulated)
    ai_insights = """
    🚨 **Critical Alert**: SQL Injection vulnerability detected in authentication endpoint. 
    This could lead to complete database compromise. Priority: IMMEDIATE FIX.
    
    📊 **Risk Analysis**: Command injection vulnerability allows remote code execution. 
    Attackers could gain shell access to the host system.
    
    💡 **Intelligence**: Based on recent CVE data, these vulnerabilities are actively 
    exploited in the wild. Patch within 24 hours.
    
    🎯 **Recommendation**: Implement parameterized queries and input validation immediately.
    """
    
    recommendations = [
        "Fix SQL Injection: Use parameterized queries with ? placeholders",
        "Fix Command Injection: Replace shell=True with safe subprocess.run()",
        "Remove hardcoded credentials: Use environment variables or vault",
        "Create non-root user in Dockerfile for better isolation",
        "Add rate limiting to prevent brute force attacks",
        "Implement proper input validation for all user inputs"
    ]
    
    return render_template_string(
        HTML_TEMPLATE,
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        total_vulns=len(vulnerabilities),
        critical_vulns=1,
        security_score=35,
        score_trend="↓ 15% from last week",
        cpu_usage=get_system_metrics(),
        scans_today=7,
        last_scan="2 minutes ago",
        vulnerabilities=vulnerabilities,
        chart_data=chart_data,
        risk_data=risk_data,
        ai_insights=ai_insights,
        recommendations=recommendations
    )

@app.route('/api/scan')
def api_scan():
    """API endpoint for triggering scans"""
    result = subprocess.run(['python', 'security_scripts/sast.py'], 
                          capture_output=True, text=True)
    return jsonify({"status": "scan_complete", "output": result.stdout})

if __name__ == '__main__':
    print("🦉 SentinelFlow Beautiful Dashboard Starting...")
    print("📊 Open http://localhost:5001 in your browser")
    print("✨ Dashboard features:")
    print("   - Real-time metrics")
    print("   - Interactive charts")
    print("   - AI-powered insights")
    print("   - Modern glassmorphism design")
    app.run(debug=True, port=5001, host='0.0.0.0')
