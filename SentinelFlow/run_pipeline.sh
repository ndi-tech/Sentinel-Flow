#!/bin/bash
echo "🦉 SentinelFlow Pipeline Starting..."
echo "================================"

# Install Flask if not present
pip install flask > /dev/null 2>&1

# Run security checks
echo "[1/4] Running SAST..."
python security_scripts/sast.py
if [ $? -ne 0 ]; then
    echo "❌ Pipeline failed at SAST"
    exit 1
fi

echo "[2/4] Scanning for secrets..."
python security_scripts/scan_secrets.py
if [ $? -ne 0 ]; then
    echo "❌ Pipeline failed at secret scan"
    exit 1
fi

echo "[3/4] Running AI vulnerability analysis..."
python ai_integration/vuln_prioritizer.py

echo "[4/4] Starting app for testing..."
python app/app.py &
APP_PID=$!
sleep 3

# Test the vulnerable endpoints
echo "Testing /login endpoint..."
curl -s -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin", "password":"password123"}' > logs/test.log

echo "Testing vulnerable endpoint..."
curl -s "http://localhost:5000/ping?host=localhost" >> logs/test.log

# Save logs
docker logs 2>/dev/null > logs/runtime.log || echo "Docker not running" > logs/runtime.log

# Run AI log analysis
python ai_integration/log_analyzer.py

# Cleanup
kill $APP_PID 2>/dev/null

echo ""
echo "✅ SentinelFlow Pipeline Complete!"
echo "📊 Check logs/runtime.log for details"
