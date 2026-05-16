#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────────────
# UkhuLab — one-click launcher
# Usage: ./start.sh
# ─────────────────────────────────────────────────────────────────────────────

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$SCRIPT_DIR/ukhulab-env"
VENV_ACTIVATE="$VENV_DIR/bin/activate"

echo ""
echo "  ██╗   ██╗██╗  ██╗██╗  ██╗██╗   ██╗██╗      █████╗ ██████╗ "
echo "  ██║   ██║██║ ██╔╝██║  ██║██║   ██║██║     ██╔══██╗██╔══██╗"
echo "  ██║   ██║█████╔╝ ███████║██║   ██║██║     ███████║██████╔╝"
echo "  ██║   ██║██╔═██╗ ██╔══██║██║   ██║██║     ██╔══██║██╔══██╗"
echo "  ╚██████╔╝██║  ██╗██║  ██║╚██████╔╝███████╗██║  ██║██████╔╝"
echo "   ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝╚═╝  ╚═╝╚═════╝ "
echo ""
echo "  2D Acoustic FDTD Simulation + RTM Migration"
echo "  ─────────────────────────────────────────────"

# Check for virtual environment
if [ ! -f "$VENV_ACTIVATE" ]; then
    echo ""
    echo "  [INFO] Virtual environment not found. Creating it..."
    python3 -m venv "$VENV_DIR"
    source "$VENV_ACTIVATE"
    echo "  [INFO] Installing dependencies..."
    pip install --quiet -r "$SCRIPT_DIR/requirements.txt"
    echo "  [INFO] Dependencies installed."
else
    source "$VENV_ACTIVATE"
fi

# Check for gfortran
if ! command -v gfortran &> /dev/null; then
    echo ""
    echo "  [WARNING] gfortran not found in PATH."
    echo "  The Fortran engine will not compile until gfortran is installed."
    echo "  Ubuntu/Debian: sudo apt install gfortran"
    echo "  Arch:          sudo pacman -S gcc-fortran"
    echo "  macOS:         brew install gcc"
    echo ""
fi

echo ""
echo "  Starting UkhuLab..."
echo ""
cd "$SCRIPT_DIR" && python run.py
