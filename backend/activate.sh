#!/bin/bash
# Backend Environment Activation Script
# Usage: source activate.sh

echo "🚀 Activating YtDownloader Backend Environment..."
echo "📦 Environment: FastAPI + Firebase + yt-dlp (Python 3.13)"

# Activate virtual environment
source venv/bin/activate

# Show environment info
echo "✅ Backend virtual environment activated (Python 3.13)"
echo "🐍 Python: $(python --version)"
echo "📋 Installed packages:"
pip list --format=columns | head -10

echo ""
echo "🎯 Quick Commands:"
echo "  Start server:     uvicorn src.main:app --reload"
echo "  Run tests:        python -m pytest"
echo "  Deactivate:       deactivate"
echo ""