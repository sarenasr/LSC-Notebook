# Quick Start Guide

## 🎯 Your environment is ready to use!

All dependencies have been successfully installed despite the disk space constraints on your main Linux partition.

## 🚀 How to Run

### Option 1: Using the activation script (easiest)

```bash
source activate.sh
python sign_language_landmark_extractor.py
```

### Option 2: Manual activation

```bash
cd "/media/santi/DOCUMENTOS/Code Linux/LSC 50 Vision"
source .venv/bin/activate
python sign_language_landmark_extractor.py
```

## ✅ What's Been Set Up

- ✓ Python virtual environment (`.venv/`) created in your project directory
- ✓ All dependencies installed:
  - MediaPipe 0.10.21
  - OpenCV 4.11.0
  - NumPy 1.26.4
- ✓ `requirements.txt` generated for easy reinstallation
- ✓ `.gitignore` created to exclude temporary files
- ✓ README with full documentation
- ✓ Temporary directory configured to use project space

## 📁 Current Structure

```
/media/santi/DOCUMENTOS/Code Linux/LSC 50 Vision/
├── .venv/                    # Virtual environment (has space here!)
├── .tmp/                     # Temporary files (avoiding full main partition)
├── Videos/                   # Your input videos
│   ├── Con Gusto/
│   ├── Gracias/
│   ├── Hola/
│   ├── Perdon/
│   └── Por Favor/
├── sign_language_landmark_extractor.py
├── pyproject.toml            # Poetry config (for future use)
├── requirements.txt          # Pip dependencies
├── activate.sh               # Quick activation script
├── README.md                 # Full documentation
└── QUICKSTART.md             # This file
```

## 🔧 About the Disk Space Issue

Your main Linux partition was full, which prevented Poetry from installing. We solved this by:

1. Creating the virtual environment in your project directory (which has space)
2. Configuring temporary directories to use project space
3. Using pip directly instead of Poetry (though your `pyproject.toml` is preserved for future use)

## 💡 Tips

- **Always activate the environment** before running the script: `source .venv/bin/activate`
- **To deactivate** when done: `deactivate`
- **To see what's installed**: `pip list`
- **To update dependencies**: `pip install --upgrade <package>`
- **Press ESC during processing** to stop the video processing early

## 🐛 If Something Goes Wrong

If you need to reinstall everything:

```bash
# Remove the virtual environment
rm -rf .venv

# Create a fresh one
python3 -m venv .venv

# Activate it
source .venv/bin/activate

# Install from requirements.txt
pip install -r requirements.txt
```

## 📞 Need Poetry Later?

When you have more disk space on your main partition, you can use Poetry by running:

```bash
poetry config virtualenvs.in-project true
poetry config cache-dir "$(pwd)/.poetry-cache"
poetry install
```

---

**You're all set! Happy coding! 🎉**

