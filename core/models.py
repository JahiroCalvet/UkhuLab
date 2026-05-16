"""
UkhuLab — Predefined Geological Models
Generates velocity models as numpy arrays and .bin files for Fortran.
Copyright (c) 2025 Jahiro Calvet
"""

import numpy as np
from pathlib import Path

# ── MODEL GENERATORS ──────────────────────────────────────────────────────────

def make_2layers(Nx, Nz, v1=1500.0, v2=2500.0):
    vel = np.zeros((Nz, Nx), dtype=np.float32)
    vel[:Nz//2, :] = v1
    vel[Nz//2:, :] = v2
    return vel

def make_3layers(Nx, Nz, v1=1500.0, v2=2500.0, v3=3500.0):
    vel = np.zeros((Nz, Nx), dtype=np.float32)
    z1 = Nz // 3
    z2 = 2 * Nz // 3
    vel[:z1, :]  = v1
    vel[z1:z2,:] = v2
    vel[z2:, :]  = v3
    return vel

def make_nlayers(Nx, Nz, velocities):
    """
    Build a model with N horizontal layers of equal thickness.
    velocities: list of float, one per layer (top to bottom).
    """
    n = len(velocities)
    vel = np.zeros((Nz, Nx), dtype=np.float32)
    boundaries = [int(round(k * Nz / n)) for k in range(n + 1)]
    for i, v in enumerate(velocities):
        z0, z1 = boundaries[i], boundaries[i + 1]
        vel[z0:z1, :] = v
    return vel

def make_dome(Nx, Nz, v_bg=1500.0, v_dome=3500.0,
              cx=None, cz=None, radius=None):
    if cx     is None: cx     = Nx // 2
    if cz     is None: cz     = int(Nz * 0.55)
    if radius is None: radius = min(Nx, Nz) // 5
    vel = np.full((Nz, Nx), v_bg, dtype=np.float32)
    X, Z = np.meshgrid(np.arange(Nx), np.arange(Nz))
    mask = (X - cx)**2 + (Z - cz)**2 <= radius**2
    vel[mask] = v_dome
    return vel

def make_multidome(Nx, Nz, v_bg=1500.0, domes=None):
    """
    Build a model with multiple circular domes.
    domes: list of dicts, each with keys:
        v_dome (float), cx (int), cz (int), radius (int)
    """
    vel = np.full((Nz, Nx), v_bg, dtype=np.float32)
    X, Z = np.meshgrid(np.arange(Nx), np.arange(Nz))
    if domes:
        for d in domes:
            cx     = d.get("cx",     Nx // 2)
            cz     = d.get("cz",     int(Nz * 0.55))
            radius = d.get("radius", min(Nx, Nz) // 5)
            v_dome = d.get("v_dome", 3500.0)
            mask = (X - cx)**2 + (Z - cz)**2 <= radius**2
            vel[mask] = v_dome
    return vel

def make_anticline(Nx, Nz, v1=1500.0, v2=2500.0, v3=3500.0,
                   amplitude=None):
    if amplitude is None: amplitude = Nz // 8
    x = np.arange(Nx)
    curve = int(Nz * 0.45) - amplitude * np.sin(np.pi * x / Nx)
    vel = np.zeros((Nz, Nx), dtype=np.float32)
    for xi in range(Nx):
        z_int = int(np.clip(curve[xi], 1, Nz - 2))
        vel[:z_int,  xi] = v1
        vel[z_int:z_int + Nz//4, xi] = v2
        vel[z_int + Nz//4:, xi] = v3
    return vel

def make_fault(Nx, Nz, v1=1500.0, v2=2500.0, v3=3500.0,
               fault_x=None, throw=None):
    if fault_x is None: fault_x = Nx // 2
    if throw   is None: throw   = Nz // 10
    base = make_3layers(Nx, Nz, v1, v2, v3)
    vel  = np.zeros_like(base)
    for xi in range(Nx):
        if xi < fault_x:
            vel[:, xi] = base[:, xi]
        else:
            shift = throw
            vel[:, xi] = np.roll(base[:, xi], shift)
    return vel

def make_gradient(Nx, Nz, v_top=1500.0, v_bot=4500.0):
    vel = np.zeros((Nz, Nx), dtype=np.float32)
    for k in range(Nz):
        vel[k, :] = v_top + (v_bot - v_top) * k / (Nz - 1)
    return vel


# ── MODEL CATALOG ─────────────────────────────────────────────────────────────

CATALOG = [
    {
        "id":       "2layers",
        "icon":     "2layers",
        "name":     {"pt": "2 Camadas Horizontais",
                     "en": "2 Horizontal Layers",
                     "es": "2 Capas Horizontales"},
        "desc":     {"pt": "Interface plana simples.\nV1=1500  V2=2500 m/s",
                     "en": "Simple flat interface.\nV1=1500  V2=2500 m/s",
                     "es": "Interfaz plana simple.\nV1=1500  V2=2500 m/s"},
        "params":   ["v1", "v2"],
        "defaults": {"v1": 1500.0, "v2": 2500.0},
        "fn":       make_2layers,
        "fn_args":  lambda p, Nx, Nz: (Nx, Nz, p["v1"], p["v2"]),
        "variable_layers": True,
    },
    {
        "id":       "3layers",
        "icon":     "3layers",
        "name":     {"pt": "3 Camadas Horizontais",
                     "en": "3 Horizontal Layers",
                     "es": "3 Capas Horizontales"},
        "desc":     {"pt": "Duas interfaces planas.\nV1=1500  V2=2500  V3=3500 m/s",
                     "en": "Two flat interfaces.\nV1=1500  V2=2500  V3=3500 m/s",
                     "es": "Dos interfaces planas.\nV1=1500  V2=2500  V3=3500 m/s"},
        "params":   ["v1", "v2", "v3"],
        "defaults": {"v1": 1500.0, "v2": 2500.0, "v3": 3500.0},
        "fn":       make_3layers,
        "fn_args":  lambda p, Nx, Nz: (Nx, Nz, p["v1"], p["v2"], p["v3"]),
        "variable_layers": True,
    },
    {
        "id":       "dome",
        "icon":     "dome",
        "name":     {"pt": "Domo de Alta Velocidade",
                     "en": "High-Velocity Dome",
                     "es": "Domo de Alta Velocidad"},
        "desc":     {"pt": "Corpo circular (analogo a sal).\nV_bg=1500  V_domo=3500 m/s",
                     "en": "Circular body (salt analogue).\nV_bg=1500  V_dome=3500 m/s",
                     "es": "Cuerpo circular (analogo de sal).\nV_bg=1500  V_domo=3500 m/s"},
        "params":   ["v_bg", "v_dome"],
        "defaults": {"v_bg": 1500.0, "v_dome": 3500.0},
        "fn":       make_dome,
        "fn_args":  lambda p, Nx, Nz: (Nx, Nz, p["v_bg"], p["v_dome"]),
        "multi_dome": True,
    },
    {
        "id":       "anticline",
        "icon":     "anticline",
        "name":     {"pt": "Anticlinal",
                     "en": "Anticline",
                     "es": "Anticlinal"},
        "desc":     {"pt": "Interface arqueada para cima.\nV1=1500  V2=2500  V3=3500 m/s",
                     "en": "Upward-arching interface.\nV1=1500  V2=2500  V3=3500 m/s",
                     "es": "Interfaz arqueada hacia arriba.\nV1=1500  V2=2500  V3=3500 m/s"},
        "params":   ["v1", "v2", "v3"],
        "defaults": {"v1": 1500.0, "v2": 2500.0, "v3": 3500.0},
        "fn":       make_anticline,
        "fn_args":  lambda p, Nx, Nz: (Nx, Nz, p["v1"], p["v2"], p["v3"]),
    },
    {
        "id":       "fault",
        "icon":     "fault",
        "name":     {"pt": "Falha Normal",
                     "en": "Normal Fault",
                     "es": "Falla Normal"},
        "desc":     {"pt": "Camadas deslocadas verticalmente.\nV1=1500  V2=2500  V3=3500 m/s",
                     "en": "Vertically offset layers.\nV1=1500  V2=2500  V3=3500 m/s",
                     "es": "Capas desplazadas verticalmente.\nV1=1500  V2=2500  V3=3500 m/s"},
        "params":   ["v1", "v2", "v3"],
        "defaults": {"v1": 1500.0, "v2": 2500.0, "v3": 3500.0},
        "fn":       make_fault,
        "fn_args":  lambda p, Nx, Nz: (Nx, Nz, p["v1"], p["v2"], p["v3"]),
    },
    {
        "id":       "gradient",
        "icon":     "gradient",
        "name":     {"pt": "Gradiente de Velocidade",
                     "en": "Velocity Gradient",
                     "es": "Gradiente de Velocidad"},
        "desc":     {"pt": "Velocidade aumenta linearmente.\nV_topo=1500  V_base=4500 m/s",
                     "en": "Linearly increasing velocity.\nV_top=1500  V_base=4500 m/s",
                     "es": "Velocidad aumenta linealmente.\nV_tope=1500  V_base=4500 m/s"},
        "params":   ["v_top", "v_bot"],
        "defaults": {"v_top": 1500.0, "v_bot": 4500.0},
        "fn":       make_gradient,
        "fn_args":  lambda p, Nx, Nz: (Nx, Nz, p["v_top"], p["v_bot"]),
    },
]


def build_model(model_id: str, params: dict, Nx: int, Nz: int) -> np.ndarray:
    """
    Build velocity array for given model_id and parameters.

    Special handling:
      - If params contains '_layer_velocities' (list), build an N-layer model.
      - If params contains '_domes' (list of dicts), build a multi-dome model.
    """
    if "_layer_velocities" in params:
        return make_nlayers(Nx, Nz, params["_layer_velocities"])

    if "_domes" in params:
        return make_multidome(Nx, Nz,
                              v_bg=params.get("v_bg", 1500.0),
                              domes=params["_domes"])

    for m in CATALOG:
        if m["id"] == model_id:
            args = m["fn_args"](params, Nx, Nz)
            return m["fn"](*args)
    return np.full((Nz, Nx), 1500.0, dtype=np.float32)


def save_model_bin(vel: np.ndarray, path: Path):
    """Save (Nz,Nx) velocity array as Fortran-compatible binary (column-major)."""
    vel.astype(np.float32).flatten(order='F').tofile(str(path))
