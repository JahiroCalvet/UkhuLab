# UkhuLab — User Tutorial

This guide walks through a complete workflow: building a geological model,
running an acoustic FDTD simulation, and generating an RTM migration image.

---

## Table of Contents

1. [Launching UkhuLab](#1-launching-ukhulab)
2. [Choosing a Geological Model](#2-choosing-a-geological-model)
3. [Understanding the Grid Parameters](#3-understanding-the-grid-parameters)
4. [Model Types Reference](#4-model-types-reference)
5. [Configuring the Seismic Source](#5-configuring-the-seismic-source)
6. [Time Stepping and CFL Condition](#6-time-stepping-and-cfl-condition)
7. [Compiling the Fortran Engine](#7-compiling-the-fortran-engine)
8. [Running the FDTD Simulation](#8-running-the-fdtd-simulation)
9. [Viewing the Wavefield](#9-viewing-the-wavefield)
10. [Reading the Seismogram](#10-reading-the-seismogram)
11. [Running RTM](#11-running-rtm)
12. [Interpreting the RTM Image](#12-interpreting-the-rtm-image)
13. [Physics Reference](#13-physics-reference)

---

## 1. Launching UkhuLab

```bash
# With virtual environment
source ukhulab-env/bin/activate
python run.py

# Or use the convenience script
./start.sh
```

The main window opens with three tabs in the top toolbar: **FDTD 2D**, **RTM**, and **Fortran 90**.

---

## 2. Choosing a Geological Model

Click **Choose Model** in the left panel. The **Model Gallery** dialog opens.

- The gallery shows six model cards, each with a color-mapped velocity thumbnail.
- Click any card to select it. The right panel updates with:
  - A live **preview** of the velocity field
  - **Velocity parameters** — adjustable spin-boxes
  - **Grid parameters** — Nx, Nz, dx, dz

Click **✓ Use this model** to confirm. The velocity model is immediately
plotted in the **Model** tab.

### Dynamic Layers (2-layer and 3-layer models)

When you select a horizontal-layer model, the velocity panel shows a
**layer list** instead of fixed V1/V2/V3 boxes:

- Use **+ Add layer** to insert a new layer below the existing ones.
- Click the **✕** button on any row to remove that layer (minimum 2 layers).
- Each layer has its own velocity spin-box.
- The preview updates in real time as you add, remove, or adjust layers.

### Multi-Dome (High-Velocity Dome model)

When you select the Dome model, the panel shows:

- **V background** — the surrounding medium velocity.
- A **Domes** section with one card per dome, each showing:
  - **V dome** — velocity inside the circular body
  - **Center X (%)** — horizontal position as a percentage of Nx
  - **Center Z (%)** — vertical position as a percentage of Nz
  - **Radius (%)** — radius as a percentage of `min(Nx, Nz)`

Use **+ Add dome** to insert additional bodies (e.g., two salt domes side by side).
Remove any dome with its **✕** button (minimum 1 dome).

---

## 3. Understanding the Grid Parameters

| Parameter | Meaning | Typical value |
|---|---|---|
| **Nx** | Number of columns (horizontal samples) | 121 – 501 |
| **Nz** | Number of rows (vertical samples / depth) | 121 – 501 |
| **dx** | Horizontal sample spacing (meters) | 5 – 25 m |
| **dz** | Vertical sample spacing (meters) | 5 – 25 m |

The physical dimensions of the model are `(Nx-1)×dx` meters wide and
`(Nz-1)×dz` meters deep.

> **Memory note:** RTM stores two full wavefields (forward + backward) for every
> time step. The estimated RAM is shown in the left panel. A 500×500 grid with
> 2000 time steps requires roughly 2 GB.

---

## 4. Model Types Reference

### 2-Layer / N-Layer Horizontal
Horizontal flat interfaces dividing the model into N layers of equal thickness.
Classic for testing normal-incidence reflections and NMO moveout.

### High-Velocity Dome (Salt Analogue)
A circular or elliptical high-velocity body embedded in a lower-velocity
background. Analogous to a salt diapir in sedimentary basins. Produces
strong diffractions and a velocity shadow zone below.

### Anticline
An upward-arching interface. Models structural traps common in hydrocarbon
exploration. The curved reflector produces a characteristic bow-tie
pattern in zero-offset data.

### Normal Fault
A 3-layer model with a vertical discontinuity. The layers on one side of
the fault are shifted vertically relative to the other. Produces
diffractions at the fault tip and discontinuous reflectors.

### Velocity Gradient
A linear velocity increase with depth (`V(z) = V_top + (V_bot − V_top) × z/Nz`).
Produces no reflections but bends ray paths, leading to turning waves.
Useful for understanding head waves and diving-wave tomography.

---

## 5. Configuring the Seismic Source

| Parameter | Description |
|---|---|
| **Source type** | Currently: Point source (Ricker wavelet) |
| **Frequency f₀ (Hz)** | Peak frequency of the Ricker wavelet. Higher = shorter pulse, better resolution, more numerical dispersion risk |
| **Amplitude** | Scale factor for the source term |

**Choosing frequency:**
- For a grid with `dx = dz = 10 m`, a 30 Hz Ricker wavelet has a dominant
  wavelength of `V/f ≈ 1500/30 = 50 m`, sampled by 5 grid points — safe.
- Rule of thumb: at least 4–5 grid points per minimum wavelength.

---

## 6. Time Stepping and CFL Condition

The **CFL (Courant–Friedrichs–Lewy)** condition determines the maximum stable
time step for the explicit FDTD scheme:

```
dt_max = dx / (sqrt(2) × V_max)
```

UkhuLab computes and displays `CFL max` automatically. Set **dt** to a value
**smaller** than `CFL max` to ensure numerical stability.

**Time steps (NPT):** total number of time steps. Total simulated time = `NPT × dt`.

**Snapshot every N steps:** controls how often a wavefield snapshot is written
to disk. Smaller values give smoother animation but use more disk space.

---

## 7. Compiling the Fortran Engine

Click **Compile Fortran**. The application runs:

```bash
gfortran -O3 -o workspace/ukhu_sim fortran/Modulos.f90 fortran/Principal.f90
```

The button turns green when compilation succeeds. This step is only needed once
(or after modifying the Fortran source).

**Prerequisites:** `gfortran` must be installed and in your PATH.
See [INSTALL.md](../INSTALL.md) for platform-specific instructions.

---

## 8. Running the FDTD Simulation

Click **▶ Run Simulation**. The Fortran engine:

1. Reads the velocity model binary from `workspace/run/current_model.bin`
2. Reads simulation parameters from `workspace/run/Entrada.txt`
3. Propagates the acoustic wavefield using the 2D FDTD scheme
4. Writes snapshot binaries (`Snapshot_00001.bin` …) every N steps
5. Writes the surface seismogram to `workspace/run/sismo.bin`

A progress indicator appears during the run. When complete, the **Wavefield**
and **Seismogram** tabs become active.

---

## 9. Viewing the Wavefield

Click the **Wavefield** tab to see a snapshot animation of the pressure field.

- Use the **play / pause** button to control the animation.
- Step forward/backward frame by frame with the arrow buttons.
- Adjust **FPS** to change animation speed.
- Change the **colormap** and **clip (%)** to highlight different amplitude ranges.

Watch for:
- The **direct wave** expanding from the source (circular wavefront)
- **Reflected waves** bouncing off interfaces
- **Diffracted waves** curving around fault tips and dome edges
- **Transmitted waves** changing speed as they cross velocity contrasts

---

## 10. Reading the Seismogram

Click the **Seismogram** tab.

**Display modes:**
- **Wiggle only (suxwigb)** — classic wiggle trace display, industry standard
- **Image (density)** — color-mapped amplitude, good for identifying arrivals
- **Wiggle + image** — both overlaid

**Clip (%):** clips the amplitude to a percentage of the maximum. Lower values
amplify weak arrivals (late reflections); higher values preserve relative amplitudes.

**What to look for:**
- **Direct arrival** — straight-line moveout at velocity V₁
- **Primary reflections** — hyperbolic moveout from each interface
- **Diffractions** — hyperbolic events originating from point scatterers
- **Multiple reflections** — arrive at roughly twice the two-way time of primaries

---

## 11. Running RTM

Click **🔊 Run RTM**. This:

1. Uses the saved seismogram as receiver data
2. Runs a **forward pass**: propagates the source wavefield and stores all snapshots
3. Runs a **backward pass**: back-propagates the receiver data in reverse time
4. Applies the **zero-lag cross-correlation imaging condition**:
   `I(x,z) = Σₜ P_fwd(x,z,t) × P_bwd(x,z,t)`

> **Memory warning:** RTM stores the full forward wavefield. For large grids and
> many time steps this can use several gigabytes of RAM. The estimated usage is
> shown in the left panel before running.

---

## 12. Interpreting the RTM Image

Click the **RTM** tab.

The image shows **reflectivity** — positions where the acoustic impedance
changes. Bright regions correspond to interfaces between velocity contrasts.

**Colormaps:** `RdBu_r` (default) shows positive/negative amplitudes symmetrically.
`seismic` and `gray` are also commonly used in industry.

**Common artifacts:**
- **Low-frequency noise** near the source — from the direct wave and surface multiples
- **Migration smiles** — residual diffraction energy not fully focused
- **Illumination shadows** — below high-velocity bodies like salt domes

---

## 13. Physics Reference

### 2D Acoustic Wave Equation

$$\frac{\partial^2 P}{\partial t^2} = v^2(x,z) \left( \frac{\partial^2 P}{\partial x^2} + \frac{\partial^2 P}{\partial z^2} \right) + s(x_s, z_s, t)$$

where:
- $P(x,z,t)$ — pressure wavefield
- $v(x,z)$ — spatially variable velocity model
- $s(x_s, z_s, t)$ — Ricker wavelet source at position $(x_s, z_s)$

### Ricker Wavelet

$$s(t) = \left(1 - 2\pi^2 f_0^2 \tau^2\right) e^{-\pi^2 f_0^2 \tau^2}, \quad \tau = t - t_0$$

where $f_0$ is the peak frequency and $t_0$ is the time delay.

### CFL Stability Condition

$$dt \leq \frac{h}{\sqrt{2} \cdot V_{\max}}, \quad h = \min(dx, dz)$$

### RTM Imaging Condition

$$I(x,z) = \sum_{t=0}^{T} P_{\text{fwd}}(x,z,t) \cdot P_{\text{bwd}}(x,z,T-t)$$

---

*UkhuLab — Copyright © 2025 Jahiro Calvet — MIT License*
