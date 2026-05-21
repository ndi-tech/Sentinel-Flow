#!/bin/bash
# Docker Container Security Scanner for SentinelFlow

echo "🐳 Grae-X Labs Docker Security Scanner"
echo "========================================"

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker Desktop"
    exit 1
fi

# Check if Trivy is installed
if ! command -v trivy &> /dev/null; then
    echo "⚠️ Trivy not found. Installing..."
    
    # Install Trivy on Windows/Git Bash
    if [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "cygwin" ]]; then
        echo "Downloading Trivy for Windows..."
        curl -L https://github.com/aquasecurity/trivy/releases/download/v0.45.0/trivy_0.45.0_Windows-64bit.zip -o trivy.zip
        unzip -o trivy.zip
        chmod +x trivy.exe
        TRIVY_CMD="./trivy.exe"
    else
        # Linux/Mac
        sudo apt-get install -y wget
        wget https://github.com/aquasecurity/trivy/releases/download/v0.45.0/trivy_0.45.0_Linux-64bit.deb
        sudo dpkg -i trivy_0.45.0_Linux-64bit.deb
        TRIVY_CMD="trivy"
    fi
else
    TRIVY_CMD="trivy"
fi

# Build Docker image if Dockerfile exists
if [ -f "Dockerfile" ]; then
    echo "📦 Building Docker image..."
    docker build -t sentinelflow-app:latest . 2>/dev/null
    
    if [ $? -eq 0 ]; then
        echo "✅ Image built: sentinelflow-app:latest"
        
        # Run Trivy scan
        echo "🔍 Scanning Docker image for vulnerabilities..."
        $TRIVY_CMD image --severity HIGH,CRITICAL --format json --output dashboard/docker_scan.json sentinelflow-app:latest
        
        if [ $? -eq 0 ]; then
            echo "✅ Docker scan complete: dashboard/docker_scan.json"
        else
            echo "⚠️ Docker scan found vulnerabilities!"
        fi
    else
        echo "⚠️ Failed to build Docker image"
    fi
else
    echo "⚠️ No Dockerfile found"
fi

echo "========================================"
