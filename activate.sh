#!/bin/bash
# Activation script for LSC 50 Vision project

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"

# Navigate to project directory
cd "$SCRIPT_DIR"

# Set temporary directory to avoid space issues on main partition
export TMPDIR="$SCRIPT_DIR/.tmp"
mkdir -p "$TMPDIR"

# Activate virtual environment
source .venv/bin/activate

echo "=========================================="
echo "LSC 50 Vision - Virtual Environment Active"
echo "=========================================="
echo "Python: $(which python)"
echo "MediaPipe: $(python -c 'import mediapipe; print(mediapipe.__version__)')"
echo ""
echo "To run the landmark extractor:"
echo "  python sign_language_landmark_extractor.py"
echo ""
echo "To deactivate:"
echo "  deactivate"
echo "=========================================="

