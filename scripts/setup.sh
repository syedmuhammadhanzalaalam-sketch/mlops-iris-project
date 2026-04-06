#!/bin/bash
# setup.sh — One-time environment setup
# Run this once on your server before starting Jenkins jobs

set -e

echo "========================================="
echo "  MLOps Project Setup"
echo "========================================="

# 1. Install Python packages
echo "[1/4] Installing Python requirements..."
pip3 install -r requirements.txt

# 2. Create required directories
echo "[2/4] Creating directories..."
mkdir -p data mlruns logs

# 3. Start MLflow tracking server (background)
echo "[3/4] Starting MLflow server on port 5000..."
nohup mlflow server \
    --host 0.0.0.0 \
    --port 5000 \
    --backend-store-uri sqlite:///mlflow.db \
    --default-artifact-root ./mlruns \
    > logs/mlflow.log 2>&1 &

sleep 3
echo "  MLflow UI → http://localhost:5000"

# 4. Verify MLflow is running
if curl -s http://localhost:5000/health > /dev/null 2>&1; then
    echo "  MLflow is running ✅"
else
    echo "  MLflow might still be starting. Check logs/mlflow.log"
fi

echo ""
echo "========================================="
echo "  Setup Complete!"
echo ""
echo "  Next Steps:"
echo "  1. Push code to GitHub"
echo "  2. Set up Jenkins Multi-branch pipeline"
echo "  3. Add Shared Library in Jenkins settings"
echo "  4. Configure SMTP for email notifications"
echo "  5. Push to 'dev' branch to trigger first pipeline"
echo "========================================="
