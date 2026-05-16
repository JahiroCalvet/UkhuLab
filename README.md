<div align="center">

# UkhuLab

### 2D Acoustic Seismic Wave Propagation — FDTD Simulation + RTM Migration

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![Fortran](https://img.shields.io/badge/Fortran-90-734F96?style=flat-square)](https://fortran-lang.org)
[![PyQt6](https://img.shields.io/badge/PyQt6-6.4+-41CD52?style=flat-square&logo=qt&logoColor=white)](https://riverbankcomputing.com/software/pyqt/)
[![License: MIT](https://img.shields.io/badge/License-MIT+Attribution-yellow?style=flat-square)](LICENSE)
[![Language](https://img.shields.io/badge/UI-EN%20%7C%20PT%20%7C%20ES-orange?style=flat-square)](#)

*A desktop application for building 2D geological velocity models, running finite-difference acoustic wave simulations, and imaging the subsurface via Reverse Time Migration.*

</div>

---

## Overview

**UkhuLab** (*ukhu* = depth, in Quechua) is an educational and research-grade desktop tool for 2D seismic exploration geophysics. It combines a **Python/PyQt6 graphical interface** with a **Fortran 90 computational engine** to deliver:

- Interactive geological model construction with real-time preview
- Full acoustic FDTD (Finite-Difference Time-Domain) wave propagation
- Reverse Time Migration (RTM) subsurface imaging
- Wavefield animation, seismogram display, and RTM image visualization

The project targets geophysics students, researchers, and professionals who want a hands-on, fully transparent environment for understanding seismic wave physics and migration algorithms — without black boxes.

---

## Screenshots

### Model Gallery — Choose & Customize Your Geology

<p align="center">
  <img src="screenshoots/1.png" alt="Model Gallery" width="88%"/>
</p>

A visual picker presents six geological model archetypes. Selecting a model opens an interactive parameter panel where velocities, grid dimensions (Nx, Nz), and spatial sampling (dx, dz) are fully adjustable. The color-mapped preview updates in real time.

---

### Dynamic N-Layer Models

<p align="center">
  <img src="screenshoots/6.png" alt="Dynamic Layers" width="88%"/>
</p>

For horizontal-layer models the parameter panel supports **adding or removing layers dynamically**. Each layer has its own velocity spin-box. The red arrows highlight: the layer list (top arrow), the added layers 4 and 5 (middle arrows), and the **+ Add layer** button (bottom arrow).

---

### Velocity Model Viewer

<p align="center">
  <img src="screenshoots/2.png" alt="Velocity Model" width="88%"/>
</p>

The **Model** tab renders the full-resolution velocity field. A high-velocity dome (3500 m/s, salt analogue) is embedded in a 1200 × 1200 m background (1500 m/s). Axis labels show true physical dimensions in meters.

---

### Seismogram

<p align="center">
  <img src="screenshoots/3.png" alt="Seismogram" width="88%"/>
</p>

After running the FDTD simulation, the **Seismogram** tab displays the recorded pressure wavefield at surface receivers in classic **wiggle trace** format. Diffractions, primary reflections, and turning waves from the dome are clearly visible. A clip-percentage slider controls amplitude normalization.

---

### RTM Image

<p align="center">
  <img src="screenshoots/4.png" alt="RTM Image" width="88%"/>
</p>

The **RTM** tab shows the migrated subsurface image produced by cross-correlating forward and backward-propagated wavefields. The dome boundary and its shadow zone are accurately reconstructed. Default colormap: `RdBu_r`.

---

### Colormap Selector

<p align="center">
  <img src="screenshoots/5.png" alt="Colormap Selector" width="88%"/>
</p>

An inline colormap picker (`RdBu_r`, `gray`, `gray_r`, `seismic`, `inferno`, `viridis`, `plasma`, `hot`, `jet`, `coolwarm`) alongside a clip-percentage slider — standard tools in seismic interpretation workflows.

---

## Features

| Category | Details |
|---|---|
| **Geological Models** | 2-layer, N-layer (dynamic), High-Velocity Dome, Multi-Dome (movable centers), Anticline, Normal Fault, Velocity Gradient |
| **Wave Equation** | 2D acoustic, constant density, finite-difference scheme |
| **Source** | Ricker wavelet — configurable peak frequency and amplitude |
| **Boundary Conditions** | Absorbing sponge layer |
| **Outputs** | Snapshots (binary), surface seismogram, RTM image |
| **Visualization** | Wavefield animation, wiggle / density / combined seismogram, RTM with colormap picker + clip slider |
| **Language** | English 🇺🇸 · Portuguese 🇧🇷 · Spanish 🇪🇸 |

---

## Architecture

```
ukhulab/
├── run.py                   # Entry point
├── ukhulab.py               # Main window & application controller
├── core/
│   ├── models.py            # Velocity model generators (N-layer, multi-dome, fault…)
│   └── engine.py            # Simulation orchestration & binary I/O
├── ui/
│   └── gallery.py           # Model Gallery dialog (PyQt6)
├── fortran/
│   ├── Principal.f90        # FDTD + RTM Fortran 90 engine
│   └── Modulos.f90          # Shared Fortran modules & types
├── assets/                  # Icons and static resources
├── workspace/
│   └── run/                 # Runtime binary I/O (snapshots, seismograms)
├── docs/
│   └── TUTORIAL.md          # Illustrated usage guide
├── requirements.txt
├── start.sh                 # One-click launcher
├── setup_git.sh             # First-time GitHub push helper
├── INSTALL.md
├── CHANGELOG.md
├── CONTRIBUTING.md
└── LICENSE
```

The Python layer handles all GUI interaction, model generation, and visualization. The Fortran 90 engine is compiled at runtime via the **Compile Fortran** button and executed as a subprocess, reading/writing binary files that Python reads back for display.

---

## Quick Start

```bash
git clone https://github.com/JahiroCalvet/ukhulab.git
cd ukhulab
python3 -m venv ukhulab-env && source ukhulab-env/bin/activate
pip install -r requirements.txt
python run.py
```

Or use the convenience script (handles venv creation automatically):

```bash
chmod +x start.sh && ./start.sh
```

### Workflow

1. Click **Choose Model** → select a geological model → adjust velocities and grid
2. Set source **frequency**, **time steps (NPT)**, and **dt**
3. Click **Compile Fortran** *(first run only — requires gfortran in PATH)*
4. Click **▶ Run Simulation**
5. Explore **Wavefield**, **Seismogram**, and **RTM** tabs
6. Click **🔊 Run RTM** → inspect the migration image

See **[docs/TUTORIAL.md](docs/TUTORIAL.md)** for a full step-by-step guide with physics explanations.

---

## Requirements

```
Python ≥ 3.10
PyQt6 ≥ 6.4
NumPy ≥ 1.24
Matplotlib ≥ 3.7
SciPy ≥ 1.10
gfortran (system package — not pip)
```

See **[INSTALL.md](INSTALL.md)** for platform-specific instructions (Linux, macOS, Windows, Arch).

---

## Physics

### 2D Acoustic Wave Equation

$$\frac{\partial^2 P}{\partial t^2} = v^2(x,z) \left( \frac{\partial^2 P}{\partial x^2} + \frac{\partial^2 P}{\partial z^2} \right) + s(x_s, z_s, t)$$

**Numerical scheme:** finite-difference time-domain (FDTD) with absorbing sponge boundaries.

**CFL stability condition:** $dt \leq h \,/\, (\sqrt{2} \cdot V_{\max})$

### RTM Imaging Condition

$$I(x,z) = \sum_{t=0}^{T} P_{\text{fwd}}(x,z,t)\cdot P_{\text{bwd}}(x,z,T-t)$$

Zero-lag cross-correlation of the forward-propagated source wavefield and the back-propagated receiver wavefield.

---

## Citation

If you use UkhuLab in academic work, please cite:

```
Calvet, J. (2025). UkhuLab: 2D Acoustic Seismic Wave Propagation —
FDTD Simulation + RTM Migration. GitHub:
https://github.com/JahiroCalvet/ukhulab
```

---

## Related Projects

| Project | Description |
|---|---|
| [seismic-format-converter](https://github.com/JahiroCalvet/seismic-format-converter) | CLI tool: SU ↔ SAC ↔ SEG-Y ↔ ASCII |
| [seismic-format-converter-gui](https://github.com/JahiroCalvet/seismic-format-converter-gui) | Desktop GUI for the format converter |
| [seismiclab](https://github.com/JahiroCalvet/seismiclab) | Earlier browser-based 2D geophysical modeling experiment (Flask) |

---

## License

**MIT License with Attribution** — see [LICENSE](LICENSE).
Copyright © 2025 Jahiro Calvet.

Free to use, modify, and distribute. Attribution required in publications, presentations, and derivative works.

---

<div align="center">
<sub>Built with Python · PyQt6 · Fortran 90 · NumPy · Matplotlib</sub>
</div>
