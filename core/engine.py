"""
UkhuLab — Simulation Engine
Compiles the Fortran code and manages simulation runs.
Copyright (c) 2025 Jahiro Calvet — MIT License with Attribution
"""

import os
import subprocess
import shutil
import glob
import numpy as np
from pathlib import Path

# Paths
ROOT       = Path(__file__).parent.parent
FORTRAN_DIR = ROOT / "fortran"
WORKSPACE  = ROOT / "workspace"
MODELS_DIR = ROOT / "models"
BINARY     = WORKSPACE / "ukhu_sim"

MODULOS    = FORTRAN_DIR / "Modulos.f90"
PRINCIPAL  = FORTRAN_DIR / "Principal.f90"


def compile_fortran(force=False):
    """
    Compile Modulos.f90 + Principal.f90 with gfortran.
    Returns (success: bool, message: str)
    """
    WORKSPACE.mkdir(exist_ok=True)

    if BINARY.exists() and not force:
        return True, "Already compiled."

    cmd = [
        "gfortran", "-O2", "-o", str(BINARY),
        str(MODULOS), str(PRINCIPAL)
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if result.returncode == 0:
            return True, "Compilation successful."
        else:
            return False, f"Compilation error:\n{result.stderr}"
    except FileNotFoundError:
        return False, "gfortran not found. Please install it:\n  sudo pacman -S gcc-fortran"
    except subprocess.TimeoutExpired:
        return False, "Compilation timed out."


def write_entrada(params: dict, run_dir: Path):
    """Write Entrada.txt from params dict."""
    model_file = params.get("model_file", "0")
    lines = [
        f"1\t\t-> Plataforma 0=Windows, 1=Linux",
        f"{params['Nx']}, {params['Nz']} -> Nx, Nz",
        f"{params['dx']}, {params['dz']}\t-> dx, dz",
        f"{model_file}, {params['c_hom']}\t->modelo de velocidade, valor homogeneo",
        f"{params['NPT']}\t\t-> NPT",
        f"{params['dt']:.6E}\t\t-> dt",
        f"{params['Amp']}, {params['fcorte']}\t-> Amp, fcorte",
        f"{params['ixf']}, {params['izf']}\t-> ixf, izf",
        f"{params['isnap']}\t\t-> isnap",
    ]
    entrada = run_dir / "Entrada.txt"
    entrada.write_text("\n".join(lines))
    return entrada


def run_simulation(params: dict, progress_callback=None):
    """
    Run the Fortran simulation.
    Calls progress_callback(step, total, msg) periodically.
    Returns (success, run_dir, message)
    """
    # Fresh run directory — preserve any pre-saved model .bin files
    run_dir = WORKSPACE / "run"
    preserved = {}
    if run_dir.exists():
        for f in run_dir.glob("*.bin"):
            preserved[f.name] = f.read_bytes()
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True)
    # Restore preserved files
    for name, data in preserved.items():
        (run_dir / name).write_bytes(data)

    # Copy model .bin if needed
    model_file = params.get("model_file", "0")
    if model_file != "0":
        # Check if already in run_dir (saved by ukhulab.py)
        if not (run_dir / model_file).exists():
            # Try MODELS_DIR
            src_path = MODELS_DIR / model_file
            if src_path.exists():
                shutil.copy(src_path, run_dir / model_file)
            else:
                return False, run_dir, f"Model file not found: {model_file}"

    # Write Entrada.txt
    entrada = write_entrada(params, run_dir)

    # Run simulation
    try:
        proc = subprocess.Popen(
            [str(BINARY)],
            cwd=str(run_dir),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )

        # Send Entrada.txt filename
        proc.stdin.write("Entrada.txt\n")
        proc.stdin.flush()

        # Read output line by line
        NPT = params.get("NPT", 1000)
        step = 0
        output_lines = []

        for line in proc.stdout:
            line = line.strip()
            output_lines.append(line)

            if "Passo de tempo" in line or "RTM passo" in line:
                try:
                    t = int(line.split("=")[-1].strip())
                    phase = "Simulação" if t <= NPT else "RTM"
                    if progress_callback:
                        progress_callback(t, NPT, f"{phase}: passo {t}/{NPT}")
                except ValueError:
                    pass

        proc.wait()

        if proc.returncode == 0:
            return True, run_dir, "Simulation complete."
        else:
            return False, run_dir, "\n".join(output_lines[-10:])

    except Exception as e:
        return False, run_dir, str(e)


def load_snapshot(run_dir: Path, index: int, Nx: int, Nz: int) -> np.ndarray:
    """Load a Snapshot_XXXXX.bin file."""
    fname = run_dir / f"Snapshot_{index:05d}.bin"
    if not fname.exists():
        return None
    data = np.fromfile(str(fname), dtype=np.float32)
    if data.size != Nx * Nz:
        return None
    return data.reshape(Nx, Nz).T   # (Nz, Nx)


def load_all_snapshots(run_dir: Path, Nx: int, Nz: int):
    """Load all Snapshot_*.bin files. Returns list of arrays."""
    files = sorted(glob.glob(str(run_dir / "Snapshot_*.bin")))
    snaps = []
    for f in files:
        data = np.fromfile(f, dtype=np.float32)
        if data.size == Nx * Nz:
            snaps.append(data.reshape(Nx, Nz).T)
    return snaps


def load_rtm(run_dir: Path, Nx: int, Nz: int) -> np.ndarray:
    """Load rtm.bin."""
    fname = run_dir / "rtm.bin"
    if not fname.exists():
        return None
    data = np.fromfile(str(fname), dtype=np.float32)
    if data.size != Nx * Nz:
        return None
    return data.reshape(Nx, Nz).T


def load_sismogram(run_dir: Path, Nx: int, NPT: int) -> np.ndarray:
    """Load sismogram → (NPT, Nx).
    Fortran writes column-major: ((sismo(i,j), i=1,NPT), j=1,Nx)

    sismo_fwd.bin  → access="direct", pure binary (no record markers)
    sismo.bin      → form="unformatted", has 4-byte record markers at start/end
    """
    expected = Nx * NPT

    # 1) Prefer sismo_fwd.bin (direct access — pure binary, no markers)
    fname_fwd = run_dir / "sismo_fwd.bin"
    if fname_fwd.exists():
        data = np.fromfile(str(fname_fwd), dtype=np.float32)
        if data.size == expected:
            return data.reshape(Nx, NPT).T  # (NPT, Nx)

    # 2) Fallback: sismo.bin (unformatted — has 4-byte int markers around record)
    fname_sismo = run_dir / "sismo.bin"
    if fname_sismo.exists():
        raw = np.fromfile(str(fname_sismo), dtype=np.uint8)
        marker_size = 4
        data_bytes = expected * 4
        # Fortran unformatted: [4-byte marker][data][4-byte marker]
        if raw.size == data_bytes + 2 * marker_size:
            data = np.frombuffer(
                raw[marker_size: marker_size + data_bytes].tobytes(),
                dtype=np.float32
            )
            return data.reshape(Nx, NPT).T
        # Last resort: pure binary without markers
        data = np.frombuffer(raw.tobytes(), dtype=np.float32)
        if data.size == expected:
            return data.reshape(Nx, NPT).T

    return None


def load_velocity_model(model_file: str, Nx: int, Nz: int) -> np.ndarray:
    """Load a .bin velocity model. Returns (Nz, Nx) array."""
    path = MODELS_DIR / model_file
    if not path.exists():
        return None
    data = np.fromfile(str(path), dtype=np.float32)
    if data.size != Nx * Nz:
        return None
    return data.reshape(Nx, Nz).T


def list_models():
    """Return list of available .bin model files."""
    MODELS_DIR.mkdir(exist_ok=True)
    return sorted([f.name for f in MODELS_DIR.glob("*.bin")])


def cfl_dt(dx, dz, vmax):
    """CFL-safe dt for 2D FDTD."""
    import math
    return 0.95 * min(dx, dz) / (vmax * math.sqrt(2))
