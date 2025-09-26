# YtDownloader - Virtual Environment Setup

This project uses **separate virtual environments** for the backend and desktop applications to maintain clean dependency isolation.

## 🏗️ Project Structure

```
ytdownloader/
├── backend/           # FastAPI server + Firebase + yt-dlp
│   ├── venv/         # Backend virtual environment
│   ├── activate.sh   # Backend environment activation script
│   └── src/          # Backend source code
├── desktop/          # PySide6 GUI application
│   ├── venv/         # Desktop virtual environment  
│   ├── activate.sh   # Desktop environment activation script
│   └── src/          # Desktop source code
└── README.md         # This file
```

## 🚀 Quick Start

### Backend Development

```bash
cd backend
source activate.sh          # Activates backend venv + shows info
uvicorn src.main:app --reload   # Start development server
```

### Desktop Development  

```bash
cd desktop
source activate.sh          # Activates desktop venv + shows info
python src/main.py          # Launch desktop application
```

## 📦 Environment Details

### Backend Environment
- **Python**: 3.13.7
- **Framework**: FastAPI + uvicorn
- **Database**: Firebase Admin SDK
- **Video Processing**: yt-dlp
- **Authentication**: python-jose, passlib
- **Location**: `backend/venv/`

### Desktop Environment
- **Python**: 3.13.7
- **GUI Framework**: PySide6 (Qt for Python)
- **HTTP Client**: requests
- **Location**: `desktop/venv/`

## 🔧 Manual Environment Management

### Create Environments (Already Done)
```bash
# Backend (Python 3.13)
cd backend && /opt/homebrew/opt/python@3.13/bin/python3.13 -m venv venv

# Desktop (Python 3.13)  
cd desktop && /opt/homebrew/opt/python@3.13/bin/python3.13 -m venv venv
```

### Activate Environments
```bash
# Backend
cd backend && source venv/bin/activate

# Desktop
cd desktop && source venv/bin/activate
```

### Install Dependencies (Already Done)
```bash
# Backend dependencies
source backend/venv/bin/activate
pip install fastapi uvicorn firebase-admin yt-dlp python-jose[cryptography] passlib[bcrypt] python-multipart

# Desktop dependencies  
source desktop/venv/bin/activate
pip install PySide6 requests
```

## 🎯 Development Workflow

1. **Choose your component**: Backend API or Desktop GUI
2. **Activate the relevant environment**: Use the activation scripts
3. **Develop**: Write code in the appropriate `src/` directory
4. **Test**: Run servers/applications using the activated environment
5. **Deactivate**: Use `deactivate` command when switching contexts

## 🔄 Switching Between Environments

```bash
# Currently in backend
deactivate                  # Exit backend environment
cd ../desktop              # Move to desktop directory
source activate.sh          # Enter desktop environment

# Or vice versa
deactivate                  # Exit desktop environment  
cd ../backend              # Move to backend directory
source activate.sh          # Enter backend environment
```

## 📋 Environment Status Check

```bash
# See which environment is active
echo $VIRTUAL_ENV

# List installed packages in current environment
pip list

# Check Python location
which python
```

## 🧹 Environment Maintenance

```bash
# Update pip in active environment
pip install --upgrade pip

# See outdated packages
pip list --outdated

# Create requirements file for current environment  
pip freeze > requirements.txt
```

## ⚠️ Important Notes

- **Always activate the correct environment** before running commands
- **Backend and desktop have different dependencies** - keep them separate
- **Use the activation scripts** for convenience and environment info
- **Deactivate properly** when switching between environments
- **Don't install packages globally** - always use the virtual environments

## 🐛 Troubleshooting

### Wrong Environment Active
```bash
deactivate
cd [backend|desktop]
source activate.sh
```

### Missing Dependencies
```bash
# Check if in correct environment
echo $VIRTUAL_ENV

# Reinstall if needed
pip install [package_name]
```

### Environment Corruption
```bash
# Remove and recreate environment
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install [dependencies...]
```

---

**🎉 Happy Development!** Use the activation scripts for the best experience.