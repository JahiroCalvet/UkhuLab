#!/usr/bin/env python3
"""
UkhuLab — Launcher
Compiles Fortran automatically on first run, then starts the PyQt6 GUI.
"""
import sys, os
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

def main():
    print("─" * 52)
    print("  ◈  UkhuLab — 2D Seismic Propagation & RTM")
    print("─" * 52)

    # Check gfortran
    import shutil
    if not shutil.which("gfortran"):
        print("  ❌ gfortran not found.")
        print("     Install it: sudo pacman -S gcc-fortran")
        sys.exit(1)

    # Check PyQt6
    try:
        import PyQt6
    except ImportError:
        print("  ❌ PyQt6 not found. Run:")
        print("     pip install PyQt6 matplotlib numpy")
        sys.exit(1)

    # Auto-compile on first run
    from core.engine import compile_fortran, BINARY
    if not BINARY.exists():
        print("  ⚙  Compiling Fortran simulation engine...")
        ok, msg = compile_fortran()
        if ok:
            print("  ✅ Compiled successfully.")
        else:
            print(f"  ❌ Compilation failed:\n{msg}")
            print("  You can still run the GUI and compile from there.")

    print("  🚀 Starting UkhuLab...")
    print("─" * 52)

    from ukhulab import main as run_app
    run_app()

if __name__ == "__main__":
    main()
