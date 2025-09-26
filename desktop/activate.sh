#!/bin/bash
# Desktop Environment Activation Script  
# Usage: source activate.sh

echo "🖥️  Activating YtDownloader Desktop Environment..."
echo "📦 Environment: PySide6 + Qt GUI (Python 3.13)"

# Activate virtual environment
source venv/bin/activate

# Show environment info
echo "✅ Desktop virtual environment activated (Python 3.13)"
echo "🐍 Python: $(python --version)" 
echo "📋 Installed packages:"
pip list --format=columns | head -10

echo ""
echo "🎯 Quick Commands:"
echo "  Run desktop app:  python src/main.py"
echo "  Qt Designer:      pyside6-designer"
echo "  Deactivate:       deactivate"
echo ""