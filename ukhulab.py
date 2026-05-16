"""
UkhuLab — 2D Seismic Wave Propagation & RTM
PyQt6 Desktop Application
Copyright (c) 2025 Jahiro Calvet — MIT License with Attribution
"""

import sys
import os
import numpy as np
from pathlib import Path

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QLabel, QComboBox, QSpinBox, QDoubleSpinBox,
    QPushButton, QSlider, QGroupBox, QTabWidget, QProgressBar,
    QFileDialog, QMessageBox, QFrame, QSizePolicy, QScrollArea,
    QStatusBar, QSplitter, QDialog
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QImage, QPixmap

import matplotlib
matplotlib.use("QtAgg")
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.ticker as ticker
import matplotlib.cm as cm

sys.path.insert(0, str(Path(__file__).parent))
from core.engine import (
    compile_fortran, run_simulation, load_all_snapshots,
    load_rtm, load_sismogram, cfl_dt, MODELS_DIR, WORKSPACE
)
from core.models import build_model, save_model_bin, CATALOG
from ui.gallery import ModelGallery, set_gallery_lang

# ── TRANSLATIONS ───────────────────────────────────────────────────────────────
LANG = {
"pt": {
    "title":          "UkhuLab — Propagação de Ondas Sísmicas 2D",
    "subtitle":       "Simulação Acústica FDTD + Migração RTM",
    "grp_model":      "Modelo Geológico",
    "btn_gallery":    "🗺  Escolher Modelo",
    "lbl_selected":   "Modelo selecionado:",
    "grp_grid":       "Grade",
    "lbl_nx": "Nx (colunas)", "lbl_nz": "Nz (linhas)",
    "lbl_dx": "dx (m)",       "lbl_dz": "dz (m)",
    "grp_source":     "Fonte Sísmica",
    "lbl_source_type":"Tipo de fonte",
    "src_point":      "Pontual",
    "src_plane":      "Onda Plana",
    "lbl_fx": "Fonte X (índice)", "lbl_fz": "Fonte Z (índice)",
    "lbl_freq":       "Frequência f₀ (Hz)",
    "lbl_amp":        "Amplitude",
    "grp_time":       "Tempo de Simulação",
    "lbl_npt":        "Passos de tempo (NPT)",
    "lbl_dt":         "Passo dt (s)",
    "lbl_dt_cfl":     "CFL máx: ",
    "lbl_isnap":      "Snapshot a cada N passos",
    "lbl_ram":        "RAM estimada (RTM):",
    "btn_compile":    "⚙  Compilar Fortran",
    "btn_run":        "▶  Iniciar Simulação",
    "btn_rtm":        "🔬  Executar RTM",
    "tab_vel":        "Modelo",
    "tab_wave":       "Campo de Onda",
    "tab_seis":       "Sismograma",
    "tab_rtm":        "RTM",
    "lbl_colormap":   "Colormap",
    "lbl_clip":       "Clip (%)",
    "lbl_fps":        "FPS",
    "btn_prev":       "◀",
    "btn_play":       "▶  Play",
    "btn_pause":      "⏸  Pause",
    "btn_next":       "▶",
    "lbl_seis_mode":  "Modo",
    "seis_mode_both": "Wiggle + Imagem",
    "seis_mode_wiggle":"Só Wiggle (suxwigb)",
    "seis_mode_image": "Só Imagem (suximage)",
    "lbl_clip_seis":  "Clip (%)",
    "lbl_vel":        "Modelo de Velocidade",
    "lbl_wave":       "Campo de Onda",
    "lbl_seis":       "Sismograma",
    "lbl_rtm_img":    "Imagem RTM",
    "lbl_dist":       "Distância (m)",
    "lbl_depth":      "Profundidade (m)",
    "lbl_time":       "Tempo (s)",
    "lbl_vel_ms":     "Velocidade (m/s)",
    "status_ready":   "Pronto",
    "status_compiling":"Compilando Fortran...",
    "status_compiled": "Compilado com sucesso ✓",
    "status_running":  "Simulando...",
    "status_done":     "Simulação concluída ✓",
    "status_rtm":      "Executando RTM...",
    "status_rtm_done": "RTM concluído ✓",
    "err_compile":     "Erro de compilação. Compile primeiro.",
    "err_no_model":    "Selecione um modelo geológico primeiro.",
    "msg_snap":        "Snapshot",
    "msg_of":          "de",
    "chip_fdtd":       "FDTD 2D",
    "chip_rtm":        "RTM",
    "chip_fortran":    "Fortran 90",
},
"en": {
    "title":          "UkhuLab — 2D Seismic Wave Propagation",
    "subtitle":       "Acoustic FDTD Simulation + RTM Migration",
    "grp_model":      "Geological Model",
    "btn_gallery":    "🗺  Choose Model",
    "lbl_selected":   "Selected model:",
    "grp_grid":       "Grid",
    "lbl_nx": "Nx (columns)", "lbl_nz": "Nz (rows)",
    "lbl_dx": "dx (m)",       "lbl_dz": "dz (m)",
    "grp_source":     "Seismic Source",
    "lbl_source_type":"Source type",
    "src_point":      "Point source",
    "src_plane":      "Plane wave",
    "lbl_fx": "Source X (index)", "lbl_fz": "Source Z (index)",
    "lbl_freq":       "Frequency f₀ (Hz)",
    "lbl_amp":        "Amplitude",
    "grp_time":       "Simulation Time",
    "lbl_npt":        "Time steps (NPT)",
    "lbl_dt":         "Time step dt (s)",
    "lbl_dt_cfl":     "CFL max: ",
    "lbl_isnap":      "Snapshot every N steps",
    "lbl_ram":        "Estimated RAM (RTM):",
    "btn_compile":    "⚙  Compile Fortran",
    "btn_run":        "▶  Run Simulation",
    "btn_rtm":        "🔬  Run RTM",
    "tab_vel":        "Model",
    "tab_wave":       "Wavefield",
    "tab_seis":       "Seismogram",
    "tab_rtm":        "RTM",
    "lbl_colormap":   "Colormap",
    "lbl_clip":       "Clip (%)",
    "lbl_fps":        "FPS",
    "btn_prev":       "◀",
    "btn_play":       "▶  Play",
    "btn_pause":      "⏸  Pause",
    "btn_next":       "▶",
    "lbl_seis_mode":  "Mode",
    "seis_mode_both": "Wiggle + Image",
    "seis_mode_wiggle":"Wiggle only (suxwigb)",
    "seis_mode_image": "Image only (suximage)",
    "lbl_clip_seis":  "Clip (%)",
    "lbl_vel":        "Velocity Model",
    "lbl_wave":       "Wavefield",
    "lbl_seis":       "Seismogram",
    "lbl_rtm_img":    "RTM Image",
    "lbl_dist":       "Distance (m)",
    "lbl_depth":      "Depth (m)",
    "lbl_time":       "Time (s)",
    "lbl_vel_ms":     "Velocity (m/s)",
    "status_ready":   "Ready",
    "status_compiling":"Compiling Fortran...",
    "status_compiled": "Compiled successfully ✓",
    "status_running":  "Running simulation...",
    "status_done":     "Simulation complete ✓",
    "status_rtm":      "Running RTM...",
    "status_rtm_done": "RTM complete ✓",
    "err_compile":     "Compilation error. Compile first.",
    "err_no_model":    "Please select a geological model first.",
    "msg_snap":        "Snapshot",
    "msg_of":          "of",
    "chip_fdtd":       "FDTD 2D",
    "chip_rtm":        "RTM",
    "chip_fortran":    "Fortran 90",
},
"es": {
    "title":          "UkhuLab — Propagación de Ondas Sísmicas 2D",
    "subtitle":       "Simulación Acústica FDTD + Migración RTM",
    "grp_model":      "Modelo Geológico",
    "btn_gallery":    "🗺  Elegir Modelo",
    "lbl_selected":   "Modelo seleccionado:",
    "grp_grid":       "Grilla",
    "lbl_nx": "Nx (columnas)", "lbl_nz": "Nz (filas)",
    "lbl_dx": "dx (m)",        "lbl_dz": "dz (m)",
    "grp_source":     "Fuente Sísmica",
    "lbl_source_type":"Tipo de fuente",
    "src_point":      "Puntual",
    "src_plane":      "Onda Plana",
    "lbl_fx": "Fuente X (índice)", "lbl_fz": "Fuente Z (índice)",
    "lbl_freq":       "Frecuencia f₀ (Hz)",
    "lbl_amp":        "Amplitud",
    "grp_time":       "Tiempo de Simulación",
    "lbl_npt":        "Pasos de tiempo (NPT)",
    "lbl_dt":         "Paso dt (s)",
    "lbl_dt_cfl":     "CFL máx: ",
    "lbl_isnap":      "Snapshot cada N pasos",
    "lbl_ram":        "RAM estimada (RTM):",
    "btn_compile":    "⚙  Compilar Fortran",
    "btn_run":        "▶  Iniciar Simulación",
    "btn_rtm":        "🔬  Ejecutar RTM",
    "tab_vel":        "Modelo",
    "tab_wave":       "Campo de Onda",
    "tab_seis":       "Sismograma",
    "tab_rtm":        "RTM",
    "lbl_colormap":   "Colormap",
    "lbl_clip":       "Clip (%)",
    "lbl_fps":        "FPS",
    "btn_prev":       "◀",
    "btn_play":       "▶  Play",
    "btn_pause":      "⏸  Pause",
    "btn_next":       "▶",
    "lbl_seis_mode":  "Modo",
    "seis_mode_both": "Wiggle + Imagen",
    "seis_mode_wiggle":"Solo Wiggle (suxwigb)",
    "seis_mode_image": "Solo Imagen (suximage)",
    "lbl_clip_seis":  "Clip (%)",
    "lbl_vel":        "Modelo de Velocidad",
    "lbl_wave":       "Campo de Onda",
    "lbl_seis":       "Sismograma",
    "lbl_rtm_img":    "Imagen RTM",
    "lbl_dist":       "Distancia (m)",
    "lbl_depth":      "Profundidad (m)",
    "lbl_time":       "Tiempo (s)",
    "lbl_vel_ms":     "Velocidad (m/s)",
    "status_ready":   "Listo",
    "status_compiling":"Compilando Fortran...",
    "status_compiled": "Compilado con éxito ✓",
    "status_running":  "Simulando...",
    "status_done":     "Simulación completada ✓",
    "status_rtm":      "Ejecutando RTM...",
    "status_rtm_done": "RTM completado ✓",
    "err_compile":     "Error de compilación. Compile primero.",
    "err_no_model":    "Seleccione un modelo geológico primero.",
    "msg_snap":        "Snapshot",
    "msg_of":          "de",
    "chip_fdtd":       "FDTD 2D",
    "chip_rtm":        "RTM",
    "chip_fortran":    "Fortran 90",
},
}

current_lang = "pt"

def t(key):
    return LANG[current_lang].get(key, LANG["en"].get(key, key))

# ── STYLE ──────────────────────────────────────────────────────────────────────
STYLE = """
QMainWindow, QWidget {
    background-color: #F8F9FC;
    color: #1A1D2E;
    font-family: 'Inter','Segoe UI','SF Pro Display',system-ui,sans-serif;
    font-size: 13px;
}
#header {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 #6C3DE8, stop:0.5 #4B7BEC, stop:1 #2BCBBA);
    min-height: 62px;
}
#header QLabel { color: white; }
QGroupBox {
    font-weight: 600; font-size: 11px; color: #8B93A5;
    border: 1px solid #E8EAF2; border-radius: 10px;
    margin-top: 18px; padding: 14px 10px 10px 10px;
    background: #FFFFFF;
}
QGroupBox::title {
    subcontrol-origin: margin; left: 12px; padding: 0 6px;
    color: #8B93A5; font-size: 10px;
    text-transform: uppercase; letter-spacing: 0.8px;
}
QLabel { color: #3D4254; font-size: 12px; }
QLabel#val { color:#6C3DE8; font-weight:700; font-size:11px;
             font-family:'JetBrains Mono','Consolas',monospace; }
QLabel#warn { color:#F7931E; font-size:10px;
              font-family:'JetBrains Mono',monospace; }
QSpinBox, QDoubleSpinBox, QComboBox {
    background:#F3F4F8; border:1.5px solid #E2E5F0;
    border-radius:8px; padding:6px 10px;
    font-size:12px; color:#1A1D2E; min-height:30px;
}
QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus { border-color:#6C3DE8; }
QComboBox::drop-down { border:none; padding-right:6px; }
QComboBox QAbstractItemView {
    background:white; border:1px solid #E2E5F0; border-radius:8px;
    selection-background-color:#EDE8FC; selection-color:#6C3DE8;
}
QPushButton {
    background:#F3F4F8; color:#3D4254; border:1.5px solid #E2E5F0;
    border-radius:9px; padding:8px 18px; font-size:12px;
    font-weight:600; min-height:34px;
}
QPushButton:hover { background:#EDE8FC; border-color:#6C3DE8; color:#6C3DE8; }
QPushButton:pressed { background:#DDD5F8; }
QPushButton:disabled { background:#F0F1F5; color:#B0B5C3; border-color:#E8EAF2; }
/* primary - uses inline style */
QPushButton#primary:hover { background:#7B50EE; color:white; border:none; }
QPushButton#primary:disabled { background:#C5BEE8; }
/* rtm - uses inline style */
QPushButton#rtm:hover { background:#F8A030; color:white; border:none; }
/* compile - uses inline style */
QPushButton#compile:hover { background:#C8E6C9; border-color:#66BB6A; }
/* lang - uses inline style */
QPushButton#lang:hover { background:rgba(255,255,255,0.28); border-color:white; }
/* lang_active - uses inline style */
QSlider::groove:horizontal { height:4px; background:#E2E5F0; border-radius:2px; }
QSlider::handle:horizontal {
    background:#6C3DE8; width:16px; height:16px;
    margin:-6px 0; border-radius:8px;
}
QSlider::sub-page:horizontal { background:#6C3DE8; border-radius:2px; }
QProgressBar {
    background:#F0F1F5; border-radius:5px; height:6px; text-align:center;
}
QProgressBar::chunk {
    background:qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 #6C3DE8,stop:1 #2BCBBA); border-radius:5px;
}
QTabWidget::pane {
    border:1px solid #E8EAF2; border-radius:10px; background:white;
}
QTabBar::tab {
    background:#F3F4F8; color:#8B93A5; padding:8px 20px;
    border-radius:8px; margin:2px; font-size:12px; font-weight:600;
}
QTabBar::tab:selected { background:white; color:#6C3DE8; }
QTabBar::tab:hover { background:#EDE8FC; color:#6C3DE8; }
QStatusBar {
    background:#F0F1F5; color:#8B93A5; font-size:11px;
    border-top:1px solid #E8EAF2;
}
QScrollArea { border:none; background:transparent; }
::-webkit-scrollbar { width:5px; }
"""


# Button style constants (inline - no CSS selector needed)
S_PRIMARY = 'QPushButton {background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #6C3DE8,stop:1 #4B7BEC);color:white;border:none;font-size:13px;font-weight:700;min-height:40px;border-radius:10px;padding:8px 18px;}QPushButton:hover{background:#7B50EE;}QPushButton:disabled{background:#C5BEE8;}'
S_RTM     = 'QPushButton{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #F7931E,stop:1 #F5515F);color:white;border:none;font-size:13px;font-weight:700;min-height:40px;border-radius:10px;padding:8px 18px;}QPushButton:hover{background:#F8A030;}QPushButton:disabled{background:#F5C5A3;}'
S_COMPILE = 'QPushButton{background:#E8F5E9;color:#2E7D32;border:1.5px solid #A5D6A7;font-size:12px;font-weight:600;min-height:34px;border-radius:9px;padding:8px 18px;}QPushButton:hover{background:#C8E6C9;border-color:#66BB6A;}'
S_LANG_ACTIVE = 'QPushButton{background:rgba(255,255,255,0.35);color:white;border:2px solid white;border-radius:6px;padding:3px 10px;font-size:11px;font-weight:700;min-height:26px;min-width:44px;}'
S_LANG    = 'QPushButton{background:rgba(255,255,255,0.15);color:white;border:1.5px solid rgba(255,255,255,0.4);border-radius:6px;padding:3px 10px;font-size:11px;font-weight:700;min-height:26px;min-width:44px;}QPushButton:hover{background:rgba(255,255,255,0.28);border-color:white;}'

COLORMAPS = ["RdBu_r","gray","gray_r","seismic","inferno",
             "viridis","plasma","hot","jet","coolwarm"]

# ── SIMULATION THREAD ──────────────────────────────────────────────────────────
class SimThread(QThread):
    progress = pyqtSignal(int, int, str)
    finished = pyqtSignal(bool, str)
    def __init__(self, params):
        super().__init__(); self.params = params
    def run(self):
        ok, run_dir, msg = run_simulation(
            self.params,
            progress_callback=lambda s,tot,m: self.progress.emit(s,tot,m))
        self.finished.emit(ok, msg)

# ── CANVAS ─────────────────────────────────────────────────────────────────────
class SeismicCanvas(FigureCanvas):
    def __init__(self):
        self.fig = Figure(facecolor="white", tight_layout=True)
        super().__init__(self.fig)
        self.setMinimumHeight(340)

    def _ax(self):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.set_facecolor("white")
        ax.tick_params(colors="#5B6476", labelsize=8)
        ax.xaxis.label.set_color("#5B6476")
        ax.yaxis.label.set_color("#5B6476")
        for sp in ax.spines.values(): sp.set_edgecolor("#E2E5F0")
        return ax

    def plot_velocity(self, data, dx, dz):
        ax = self._ax()
        Nz, Nx = data.shape
        im = ax.imshow(data, extent=[0,Nx*dx,Nz*dz,0],
                       cmap="jet", aspect="auto")
        cb = self.fig.colorbar(im, ax=ax, pad=0.02, shrink=0.9)
        cb.set_label(t("lbl_vel_ms"), fontsize=8, color="#5B6476")
        cb.ax.tick_params(colors="#5B6476", labelsize=7)
        ax.set_xlabel(t("lbl_dist"), fontsize=8)
        ax.set_ylabel(t("lbl_depth"), fontsize=8)
        ax.set_title(t("lbl_vel"), fontsize=11,
                     fontweight="bold", color="#1A1D2E", pad=8)
        self.fig.patch.set_facecolor("white")
        self.draw()

    def plot_snapshot(self, data, dx, dz, time_val, cmap="RdBu_r", clip_pct=98):
        ax = self._ax()
        Nz, Nx = data.shape
        clip = np.percentile(np.abs(data), clip_pct) or 1e-10
        ax.imshow(data, extent=[0,Nx*dx,Nz*dz,0],
                  cmap=cmap, aspect="auto", vmin=-clip, vmax=clip,
                  interpolation="bilinear")
        ax.set_xlabel(t("lbl_dist"), fontsize=8)
        ax.set_ylabel(t("lbl_depth"), fontsize=8)
        ax.set_title(f"{t('lbl_wave')}  t = {time_val:.4f} s",
                     fontsize=11, fontweight="bold", color="#1A1D2E", pad=8)
        self.fig.patch.set_facecolor("white")
        self.draw()

    def plot_seismogram(self, seis, dt, dx, clip_pct=95, style="both"):
        ax = self._ax()
        nt, Nx = seis.shape
        t_max = nt * dt
        t_arr = np.linspace(0, t_max, nt)
        rec_x = np.arange(Nx) * dx

        s = seis.copy().astype(np.float64)

        # AGC — Automatic Gain Control: normalize by local RMS in sliding window.
        # Balances near-source direct wave vs distant reflections, avoiding the
        # "dark hole" near the source caused by per-trace max normalization.
        agc_win = max(1, int(0.1 / dt))  # window ~10% of total time
        half = agc_win // 2
        from numpy.lib.stride_tricks import sliding_window_view
        for i in range(Nx):
            tr = s[:, i]
            # pad to allow full window at edges
            padded = np.pad(tr, half, mode='edge')
            windows = sliding_window_view(padded, agc_win + 1)
            rms = np.sqrt(np.mean(windows**2, axis=1))
            rms = np.where(rms < 1e-20, 1.0, rms)
            s[:, i] = tr / rms

        clip = np.percentile(np.abs(s[s != 0]), clip_pct) if np.any(s != 0) else 1.0
        clip = max(clip, 1e-12)
        s = np.clip(s, -clip, clip)

        if style in ("image", "both"):
            ax.imshow(s,
                extent=[float(rec_x[0])-dx*0.5, float(rec_x[-1])+dx*0.5, t_max, 0],
                cmap="gray", aspect="auto", vmin=-1.0, vmax=1.0,
                interpolation="bilinear")

        if style in ("wiggle", "both") and Nx > 1:
            step = max(1, Nx // 80)
            sep  = dx * step
            amp  = sep * 0.45
            for i in range(0, Nx, step):
                x0 = float(rec_x[i])
                tr = s[:, i] * amp
                ax.fill_betweenx(t_arr, x0, x0+tr,
                    where=(tr >= 0), color="black", alpha=0.85, linewidth=0)
                ax.plot(x0+tr, t_arr, "k-", lw=0.35, alpha=0.55)

        ax.set_xlabel(t("lbl_dist"), fontsize=9)
        ax.set_ylabel(t("lbl_time"), fontsize=9)
        ax.set_title(t("lbl_seis"), fontsize=11,
                     fontweight="bold", color="#1A1D2E", pad=8)
        ax.set_xlim(float(rec_x[0])-dx, float(rec_x[-1])+dx)
        ax.set_ylim(t_max, 0)
        ax.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.3f"))
        ax.grid(axis="y", color="#eeeeee", lw=0.4, linestyle="--")
        self.fig.patch.set_facecolor("white")
        self.draw()

    def plot_rtm(self, data, dx, dz, cmap="gray", clip_pct=98):
        ax = self._ax()
        Nz, Nx = data.shape
        clip = np.percentile(np.abs(data), clip_pct) or 1.0
        ax.imshow(data, extent=[0,Nx*dx,Nz*dz,0],
                  cmap=cmap, aspect="auto", vmin=-clip, vmax=clip,
                  interpolation="bilinear")
        ax.set_xlabel(t("lbl_dist"), fontsize=9)
        ax.set_ylabel(t("lbl_depth"), fontsize=9)
        ax.set_title(t("lbl_rtm_img"), fontsize=11,
                     fontweight="bold", color="#1A1D2E", pad=8)
        self.fig.patch.set_facecolor("white")
        self.draw()

# ── MAIN WINDOW ────────────────────────────────────────────────────────────────
class UkhuLab(QMainWindow):
    def __init__(self):
        super().__init__()
        self.resize(1400, 860)
        self.setMinimumSize(1100, 720)

        # ── Persistent state (survives lang change) ───────────────────────────
        # Check if already compiled from previous session
        from core.engine import BINARY
        self.compiled = BINARY.exists()
        self.snapshots         = []
        self.snap_idx          = 0
        self.snap_timer        = QTimer(self)
        self.snap_timer.timeout.connect(self._snap_next)
        self.run_dir           = None
        self.sim_params        = {}
        self.current_model_id  = None
        self.current_model_params = {}
        self._current_vel      = None
        self._seis_data        = None
        self._seis_dt          = 0.001
        self._seis_dx          = 10.0
        self._rtm_data         = None
        self._active_tab       = 0

        # ── Spin/combo values (restored after lang rebuild) ───────────────────
        self._vals = dict(
            nx=121, nz=121, dx=10.0, dz=10.0,
            fx=60, fz=3, freq=30.0, amp=1.0,
            npt=1000, dt=0.001, isnap=100,
            src_idx=0,
            cmap_snap=0, clip_snap=98, fps=4,
            seis_mode=0, clip_seis=95,
            cmap_rtm=0, clip_rtm=98,
        )

        self._build_ui()
        self.setStyleSheet(STYLE)

    # ── BUILD / REBUILD UI ────────────────────────────────────────────────────
    def _build_ui(self):
        """Full initial build including status bar."""
        self.setWindowTitle(t("title"))
        self._build_central()
        self._restore_vals()   # populate spins with _vals defaults
        # Status bar created once, never destroyed
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.prog_bar = QProgressBar()
        self.prog_bar.setMaximumWidth(200); self.prog_bar.setMaximumHeight(12)
        self.prog_bar.hide()
        self.status_bar.addPermanentWidget(self.prog_bar)
        self._set_status(t("status_ready"))

    def _build_central(self):
        """Build/rebuild central widget (header + sidebar + content)."""
        self.setWindowTitle(t("title"))
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0,0,0,0); root.setSpacing(0)
        root.addWidget(self._make_header())

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self._make_sidebar())
        splitter.addWidget(self._make_content())
        splitter.setSizes([310, 1090]); splitter.setHandleWidth(1)
        root.addWidget(splitter, 1)

        # Restore tab
        self.tabs.setCurrentIndex(self._active_tab)

    def _rebuild_ui(self):
        """Rebuild only central widget (sidebar+content) for language change.
        Status bar is kept to avoid breaking prog_bar and status references.
        """
        self._save_vals()
        # Only remove central widget, NOT the status bar
        old = self.takeCentralWidget()
        if old: old.deleteLater()
        # Rebuild central widget only
        self._build_central()
        self.setStyleSheet(STYLE)
        self._restore_vals()
        # Redraw any existing data
        if self._current_vel is not None:
            self.canvas_vel.plot_velocity(
                self._current_vel, self._vals["dx"], self._vals["dz"])
        if self._seis_data is not None:
            self._replot_seis()
        if self._rtm_data is not None:
            self._replot_rtm()

    def _save_vals(self):
        try:
            self._vals.update(
                nx=self.spin_nx.value(), nz=self.spin_nz.value(),
                dx=self.spin_dx.value(), dz=self.spin_dz.value(),
                fx=self.spin_fx.value(), fz=self.spin_fz.value(),
                freq=self.spin_freq.value(), amp=self.spin_amp.value(),
                npt=self.spin_npt.value(), dt=self.spin_dt.value(),
                isnap=self.spin_isnap.value(),
                src_idx=self.cmb_source.currentIndex(),
                cmap_snap=self.cmb_cmap_snap.currentIndex(),
                clip_snap=self.slider_clip.value(),
                fps=self.spin_fps.value(),
                seis_mode=self.cmb_seis_mode.currentIndex(),
                clip_seis=self.slider_clip_seis.value(),
                cmap_rtm=self.cmb_cmap_rtm.currentIndex(),
                clip_rtm=self.slider_clip_rtm.value(),
            )
            self._active_tab = self.tabs.currentIndex()
        except Exception:
            pass

    def _restore_vals(self):
        try:
            v = self._vals
            self.spin_nx.setValue(v["nx"]); self.spin_nz.setValue(v["nz"])
            self.spin_dx.setValue(v["dx"]); self.spin_dz.setValue(v["dz"])
            self.spin_fx.setValue(v["fx"]); self.spin_fz.setValue(v["fz"])
            self.spin_freq.setValue(v["freq"]); self.spin_amp.setValue(v["amp"])
            self.spin_npt.setValue(v["npt"]); self.spin_dt.setValue(v["dt"])
            self.spin_isnap.setValue(v["isnap"])
            self.cmb_source.setCurrentIndex(v["src_idx"])
            self.cmb_cmap_snap.setCurrentIndex(v["cmap_snap"])
            self.slider_clip.setValue(v["clip_snap"])
            self.spin_fps.setValue(v["fps"])
            self.cmb_seis_mode.setCurrentIndex(v["seis_mode"])
            self.slider_clip_seis.setValue(v["clip_seis"])
            self.cmb_cmap_rtm.setCurrentIndex(v["cmap_rtm"])
            self.slider_clip_rtm.setValue(v["clip_rtm"])
            self._update_model_label()
            self._update_cfl()
            self._update_mem()
            # Restore button states
            self.btn_run.setEnabled(self.compiled)
            self.btn_rtm.setEnabled(self._rtm_data is not None)
        except Exception:
            pass

    # ── HEADER ────────────────────────────────────────────────────────────────
    def _make_header(self):
        bar = QFrame(); bar.setObjectName("header"); bar.setFixedHeight(62)
        h = QHBoxLayout(bar); h.setContentsMargins(20,0,20,0)

        logo = QLabel("◈  UkhuLab")
        logo.setFont(QFont("SF Pro Display", 18, QFont.Weight.Bold))
        logo.setObjectName("header"); h.addWidget(logo)

        sub = QLabel(t("subtitle"))
        sub.setFont(QFont("SF Pro Display", 10)); sub.setObjectName("header")
        sub.setStyleSheet("color:rgba(255,255,255,0.7);margin-left:8px;")
        h.addWidget(sub); h.addStretch()

        for chip_key in ["chip_fdtd","chip_rtm","chip_fortran"]:
            lbl = QLabel(t(chip_key))
            lbl.setStyleSheet(
                "background:rgba(255,255,255,0.2);color:white;"
                "border-radius:5px;padding:2px 8px;font-size:10px;"
                "font-weight:700;margin-left:4px;"); h.addWidget(lbl)

        h.addSpacing(16)
        self.lang_btns = {}
        for code, flag in [("pt","🇧🇷"),("en","🇺🇸"),("es","🇧🇴")]:
            btn = QPushButton(f"{flag} {code.upper()}")
            btn.setStyleSheet(S_LANG_ACTIVE if code==current_lang else S_LANG)
            btn.clicked.connect(lambda _, c=code: self._set_lang(c))
            self.lang_btns[code] = btn
            h.addWidget(btn)
        return bar

    # ── SIDEBAR ───────────────────────────────────────────────────────────────
    def _make_sidebar(self):
        sidebar = QWidget(); sidebar.setFixedWidth(310)
        sidebar.setStyleSheet("background:#FFFFFF;border-right:1px solid #E8EAF2;")
        scroll = QScrollArea(); scroll.setWidget(sidebar)
        scroll.setWidgetResizable(True); scroll.setFixedWidth(310)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("QScrollArea{border:none;background:#FFFFFF;}")

        lay = QVBoxLayout(sidebar)
        lay.setContentsMargins(14,14,14,14); lay.setSpacing(10)

        # ── Model ────────────────────────────────────────────────────────────
        grp = QGroupBox(t("grp_model")); gm = QVBoxLayout(grp); gm.setSpacing(8)
        self.lbl_model_thumb = QLabel()
        self.lbl_model_thumb.setFixedHeight(90)
        self.lbl_model_thumb.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_model_thumb.setStyleSheet(
            "background:#F8F9FC;border-radius:8px;border:1px solid #E8EAF2;")
        self.lbl_model_name = QLabel("—")
        self.lbl_model_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_model_name.setWordWrap(True)
        self.lbl_model_name.setStyleSheet(
            "font-size:12px;font-weight:700;color:#6C3DE8;"
            "background:#EDE8FC;border-radius:8px;padding:6px;")
        self.btn_gallery = QPushButton(t("btn_gallery"))
        self.btn_gallery.setStyleSheet('QPushButton {background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #6C3DE8,stop:1 #4B7BEC);color:white;border:none;font-size:13px;font-weight:700;min-height:40px;border-radius:10px;padding:8px 18px;}QPushButton:hover{background:#7B50EE;}QPushButton:disabled{background:#C5BEE8;}')
        self.btn_gallery.setMinimumHeight(38)
        self.btn_gallery.clicked.connect(self._open_gallery)
        gm.addWidget(self.lbl_model_thumb)
        gm.addWidget(self.lbl_model_name)
        gm.addWidget(self.btn_gallery)
        lay.addWidget(grp)

        # ── Grid ─────────────────────────────────────────────────────────────
        grp2 = QGroupBox(t("grp_grid")); gg = QGridLayout(grp2); gg.setSpacing(6)
        self.spin_nx = QSpinBox(); self.spin_nx.setRange(10,1000)
        self.spin_nz = QSpinBox(); self.spin_nz.setRange(10,1000)
        self.spin_dx = QDoubleSpinBox(); self.spin_dx.setRange(0.1,1000); self.spin_dx.setSuffix(" m")
        self.spin_dz = QDoubleSpinBox(); self.spin_dz.setRange(0.1,1000); self.spin_dz.setSuffix(" m")
        for sp in [self.spin_nx,self.spin_nz,self.spin_dx,self.spin_dz]:
            sp.valueChanged.connect(self._update_cfl)
            sp.valueChanged.connect(self._update_mem)
        gg.addWidget(QLabel(t("lbl_nx")),0,0); gg.addWidget(self.spin_nx,0,1)
        gg.addWidget(QLabel(t("lbl_nz")),1,0); gg.addWidget(self.spin_nz,1,1)
        gg.addWidget(QLabel(t("lbl_dx")),2,0); gg.addWidget(self.spin_dx,2,1)
        gg.addWidget(QLabel(t("lbl_dz")),3,0); gg.addWidget(self.spin_dz,3,1)
        lay.addWidget(grp2)

        # ── Source ───────────────────────────────────────────────────────────
        grp3 = QGroupBox(t("grp_source")); gs = QGridLayout(grp3); gs.setSpacing(6)
        self.cmb_source = QComboBox()
        self.cmb_source.addItems([t("src_point"), t("src_plane")])
        self.cmb_source.currentIndexChanged.connect(
            lambda i: self.spin_fx.setEnabled(i == 0))
        self.spin_fx = QSpinBox(); self.spin_fx.setRange(1,999)
        self.spin_fz = QSpinBox(); self.spin_fz.setRange(1,999)
        self.spin_freq = QDoubleSpinBox(); self.spin_freq.setRange(1,500); self.spin_freq.setSuffix(" Hz")
        self.spin_amp  = QDoubleSpinBox(); self.spin_amp.setRange(0.01,100)
        gs.addWidget(QLabel(t("lbl_source_type")),0,0); gs.addWidget(self.cmb_source,0,1)
        gs.addWidget(QLabel(t("lbl_fx")),1,0);          gs.addWidget(self.spin_fx,1,1)
        gs.addWidget(QLabel(t("lbl_fz")),2,0);          gs.addWidget(self.spin_fz,2,1)
        gs.addWidget(QLabel(t("lbl_freq")),3,0);        gs.addWidget(self.spin_freq,3,1)
        gs.addWidget(QLabel(t("lbl_amp")),4,0);         gs.addWidget(self.spin_amp,4,1)
        lay.addWidget(grp3)

        # ── Time ─────────────────────────────────────────────────────────────
        grp4 = QGroupBox(t("grp_time")); gt = QGridLayout(grp4); gt.setSpacing(6)
        self.spin_npt   = QSpinBox(); self.spin_npt.setRange(100,50000)
        self.spin_dt    = QDoubleSpinBox(); self.spin_dt.setRange(1e-7,0.1); self.spin_dt.setDecimals(6); self.spin_dt.setSingleStep(0.0001)
        self.spin_isnap = QSpinBox(); self.spin_isnap.setRange(1,10000)
        self.lbl_cfl = QLabel(); self.lbl_cfl.setObjectName("val")
        self.lbl_mem = QLabel(); self.lbl_mem.setObjectName("warn")
        self.spin_npt.valueChanged.connect(self._update_mem)
        gt.addWidget(QLabel(t("lbl_npt")),  0,0); gt.addWidget(self.spin_npt,  0,1)
        gt.addWidget(QLabel(t("lbl_dt")),   1,0); gt.addWidget(self.spin_dt,   1,1)
        gt.addWidget(self.lbl_cfl,          2,0,1,2)
        gt.addWidget(QLabel(t("lbl_isnap")),3,0); gt.addWidget(self.spin_isnap,3,1)
        gt.addWidget(QLabel(t("lbl_ram")),  4,0); gt.addWidget(self.lbl_mem,   4,1)
        lay.addWidget(grp4)

        # ── Action buttons ────────────────────────────────────────────────────
        self.btn_compile = QPushButton(t("btn_compile"))
        self.btn_compile.setStyleSheet('QPushButton{background:#E8F5E9;color:#2E7D32;border:1.5px solid #A5D6A7;font-size:12px;font-weight:600;min-height:34px;border-radius:9px;padding:8px 18px;}QPushButton:hover{background:#C8E6C9;border-color:#66BB6A;}')
        self.btn_compile.clicked.connect(self._compile)

        self.btn_run = QPushButton(t("btn_run"))
        self.btn_run.setStyleSheet('QPushButton {background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #6C3DE8,stop:1 #4B7BEC);color:white;border:none;font-size:13px;font-weight:700;min-height:40px;border-radius:10px;padding:8px 18px;}QPushButton:hover{background:#7B50EE;}QPushButton:disabled{background:#C5BEE8;}')
        self.btn_run.clicked.connect(self._run_sim)
        self.btn_run.setEnabled(self.compiled)

        self.btn_rtm = QPushButton(t("btn_rtm"))
        self.btn_rtm.setStyleSheet('QPushButton{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #F7931E,stop:1 #F5515F);color:white;border:none;font-size:13px;font-weight:700;min-height:40px;border-radius:10px;padding:8px 18px;}QPushButton:hover{background:#F8A030;}QPushButton:disabled{background:#F5C5A3;}')
        self.btn_rtm.clicked.connect(self._show_rtm)
        self.btn_rtm.setEnabled(self._rtm_data is not None)

        lay.addWidget(self.btn_compile)
        lay.addWidget(self.btn_run)
        lay.addWidget(self.btn_rtm)
        lay.addStretch()
        return scroll

    # ── CONTENT ───────────────────────────────────────────────────────────────
    def _make_content(self):
        w = QWidget(); lay = QVBoxLayout(w)
        lay.setContentsMargins(16,14,16,14); lay.setSpacing(12)
        self.tabs = QTabWidget(); lay.addWidget(self.tabs)

        # Tab 0: Velocity model
        tv = QWidget(); tl = QVBoxLayout(tv)
        self.canvas_vel = SeismicCanvas(); tl.addWidget(self.canvas_vel)
        self.tabs.addTab(tv, t("tab_vel"))

        # Tab 1: Wavefield snapshots
        ts = QWidget(); tsl = QVBoxLayout(ts); tsl.setSpacing(8)
        ctrl = QHBoxLayout()
        self.btn_prev_snap = QPushButton(t("btn_prev")); self.btn_prev_snap.setMaximumWidth(46); self.btn_prev_snap.clicked.connect(self._snap_prev)
        self.btn_play_snap = QPushButton(t("btn_play")); self.btn_play_snap.setMinimumWidth(90); self.btn_play_snap.clicked.connect(self._snap_toggle)
        self.btn_next_snap = QPushButton(t("btn_next")); self.btn_next_snap.setMaximumWidth(46); self.btn_next_snap.clicked.connect(self._snap_next_btn)
        self.slider_snap   = QSlider(Qt.Orientation.Horizontal); self.slider_snap.valueChanged.connect(self._snap_goto)
        self.lbl_snap_info = QLabel("—"); self.lbl_snap_info.setObjectName("val"); self.lbl_snap_info.setMinimumWidth(130)
        self.spin_fps      = QSpinBox(); self.spin_fps.setRange(1,30); self.spin_fps.setPrefix("FPS: "); self.spin_fps.setMaximumWidth(86)
        self.cmb_cmap_snap = QComboBox(); self.cmb_cmap_snap.addItems(COLORMAPS); self.cmb_cmap_snap.setMaximumWidth(110); self.cmb_cmap_snap.currentTextChanged.connect(self._redraw_snap)
        self.slider_clip   = QSlider(Qt.Orientation.Horizontal); self.slider_clip.setRange(50,100); self.slider_clip.setMaximumWidth(100); self.slider_clip.valueChanged.connect(self._redraw_snap)
        self.lbl_clip_snap = QLabel("98%"); self.lbl_clip_snap.setObjectName("val"); self.slider_clip.valueChanged.connect(lambda v: self.lbl_clip_snap.setText(f"{v}%"))
        ctrl.addWidget(self.btn_prev_snap); ctrl.addWidget(self.btn_play_snap); ctrl.addWidget(self.btn_next_snap)
        ctrl.addWidget(self.slider_snap,1); ctrl.addWidget(self.lbl_snap_info); ctrl.addWidget(self.spin_fps)
        ctrl.addWidget(QLabel(t("lbl_colormap"))); ctrl.addWidget(self.cmb_cmap_snap)
        ctrl.addWidget(QLabel(t("lbl_clip"))); ctrl.addWidget(self.slider_clip); ctrl.addWidget(self.lbl_clip_snap)
        tsl.addLayout(ctrl)
        self.canvas_snap = SeismicCanvas(); tsl.addWidget(self.canvas_snap)
        self.tabs.addTab(ts, t("tab_wave"))

        # Tab 2: Seismogram
        tse = QWidget(); tsel = QVBoxLayout(tse); tsel.setSpacing(8)
        sc = QHBoxLayout()
        self.cmb_seis_mode = QComboBox()
        self.cmb_seis_mode.addItems([t("seis_mode_both"),t("seis_mode_wiggle"),t("seis_mode_image")])
        self.cmb_seis_mode.setMaximumWidth(190); self.cmb_seis_mode.currentIndexChanged.connect(self._replot_seis)
        self.slider_clip_seis = QSlider(Qt.Orientation.Horizontal); self.slider_clip_seis.setRange(50,100); self.slider_clip_seis.setValue(95); self.slider_clip_seis.setMaximumWidth(120); self.slider_clip_seis.valueChanged.connect(self._replot_seis)
        self.lbl_clip_seis = QLabel("95%"); self.lbl_clip_seis.setObjectName("val"); self.slider_clip_seis.valueChanged.connect(lambda v: self.lbl_clip_seis.setText(f"{v}%"))
        sc.addWidget(QLabel(t("lbl_seis_mode"))); sc.addWidget(self.cmb_seis_mode)
        sc.addSpacing(12); sc.addWidget(QLabel(t("lbl_clip_seis"))); sc.addWidget(self.slider_clip_seis); sc.addWidget(self.lbl_clip_seis); sc.addStretch()
        tsel.addLayout(sc)
        self.canvas_seis = SeismicCanvas(); tsel.addWidget(self.canvas_seis)
        self.tabs.addTab(tse, t("tab_seis"))

        # Tab 3: RTM
        tr = QWidget(); trl = QVBoxLayout(tr); trl.setSpacing(8)
        rc = QHBoxLayout()
        self.cmb_cmap_rtm = QComboBox(); self.cmb_cmap_rtm.addItems(COLORMAPS); self.cmb_cmap_rtm.setMaximumWidth(130); self.cmb_cmap_rtm.currentTextChanged.connect(self._replot_rtm)
        self.slider_clip_rtm = QSlider(Qt.Orientation.Horizontal); self.slider_clip_rtm.setRange(50,100); self.slider_clip_rtm.setValue(98); self.slider_clip_rtm.setMaximumWidth(120); self.slider_clip_rtm.valueChanged.connect(self._replot_rtm)
        self.lbl_clip_rtm = QLabel("98%"); self.lbl_clip_rtm.setObjectName("val"); self.slider_clip_rtm.valueChanged.connect(lambda v: self.lbl_clip_rtm.setText(f"{v}%"))
        rc.addWidget(QLabel(t("lbl_colormap"))); rc.addWidget(self.cmb_cmap_rtm)
        rc.addWidget(QLabel(t("lbl_clip"))); rc.addWidget(self.slider_clip_rtm); rc.addWidget(self.lbl_clip_rtm); rc.addStretch()
        trl.addLayout(rc)
        self.canvas_rtm = SeismicCanvas(); trl.addWidget(self.canvas_rtm)
        self.tabs.addTab(tr, t("tab_rtm"))

        return w

    # ── LANGUAGE ──────────────────────────────────────────────────────────────
    def _set_lang(self, code):
        global current_lang
        current_lang = code
        set_gallery_lang(code)
        self._rebuild_ui()

    # ── MODEL GALLERY ─────────────────────────────────────────────────────────
    def _open_gallery(self):
        dlg = ModelGallery(self, lang=current_lang)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            mid, params, Nx, Nz, dx, dz = dlg.get_result()
            self.current_model_id     = mid
            self.current_model_params = params
            self.spin_nx.setValue(Nx); self.spin_nz.setValue(Nz)
            self.spin_dx.setValue(dx); self.spin_dz.setValue(dz)
            vel = build_model(mid, params, Nx, Nz)
            self._current_vel = vel
            self._update_model_label()
            self.canvas_vel.plot_velocity(vel, dx, dz)
            self._update_thumb(vel)
            self.tabs.setCurrentIndex(0)
            self._update_cfl()

    def _update_model_label(self):
        if self.current_model_id is None:
            return
        for m in CATALOG:
            if m["id"] == self.current_model_id:
                self.lbl_model_name.setText(
                    m["name"].get(current_lang, m["name"]["en"]))
                break

    def _update_thumb(self, vel):
        mn, mx = vel.min(), vel.max()
        arr = ((vel - mn) / (mx - mn + 1e-8) * 255).astype("uint8")
        colored = cm.jet(arr / 255.0)
        rgb = (colored[:,:,:3]*255).astype("uint8")
        h, w = rgb.shape[:2]
        img = QImage(rgb.tobytes(), w, h, 3*w, QImage.Format.Format_RGB888)
        pix = QPixmap.fromImage(img).scaled(
            220, 88, Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation)
        self.lbl_model_thumb.setPixmap(pix)

    # ── CFL / MEM ─────────────────────────────────────────────────────────────
    def _update_cfl(self):
        try:
            dx = self.spin_dx.value(); dz = self.spin_dz.value()
            dt = cfl_dt(dx, dz, 5000.0)
            self.lbl_cfl.setText(f"{t('lbl_dt_cfl')}{dt:.6f} s")
            self.spin_dt.setValue(round(dt * 0.9, 7))
        except Exception:
            pass

    def _update_mem(self):
        try:
            mb = self.spin_npt.value()*self.spin_nx.value()*self.spin_nz.value()*4/1024**2
            col = "#F7931E" if mb > 500 else "#2BCBBA"
            self.lbl_mem.setStyleSheet(f"font-size:10px;color:{col};font-family:'JetBrains Mono',monospace;")
            self.lbl_mem.setText(f"≈ {mb:.0f} MB")
        except Exception:
            pass

    # ── STATUS ────────────────────────────────────────────────────────────────
    def _set_status(self, msg, info=""):
        self.status_bar.showMessage(msg)

    # ── COMPILE ───────────────────────────────────────────────────────────────
    def _compile(self):
        self._set_status(t("status_compiling"))
        self.btn_compile.setEnabled(False)
        ok, msg = compile_fortran(force=True)
        self.btn_compile.setEnabled(True)
        if ok:
            self.compiled = True
            self.btn_run.setEnabled(True)
            self._set_status(t("status_compiled"))
        else:
            self._set_status(t("err_compile"))
            QMessageBox.critical(self, "Compilation Error", msg)

    # ── SIMULATION ────────────────────────────────────────────────────────────
    def _collect_params(self):
        Nx = self.spin_nx.value(); Nz = self.spin_nz.value()
        dx = self.spin_dx.value(); dz = self.spin_dz.value()
        plane = self.cmb_source.currentIndex() == 1

        model_bin = "0"
        if self.current_model_id:
            vel = build_model(self.current_model_id,
                              self.current_model_params, Nx, Nz)
            self._current_vel = vel
            tmp = WORKSPACE / "run"
            tmp.mkdir(parents=True, exist_ok=True)
            save_model_bin(vel, tmp / "current_model.bin")
            model_bin = "current_model.bin"

        return dict(
            model_file=model_bin, c_hom=1500.0,
            Nx=Nx, Nz=Nz, dx=dx, dz=dz,
            NPT=self.spin_npt.value(), dt=self.spin_dt.value(),
            Amp=self.spin_amp.value(), fcorte=self.spin_freq.value(),
            ixf=Nx//2 if plane else self.spin_fx.value(),
            izf=self.spin_fz.value(),
            isnap=self.spin_isnap.value(),
        )

    def _run_sim(self):
        if not self.compiled:
            QMessageBox.warning(self, "", t("err_compile")); return
        if self.current_model_id is None:
            QMessageBox.warning(self, "", t("err_no_model")); return
        params = self._collect_params()
        self.sim_params = params
        self.btn_run.setEnabled(False); self.btn_rtm.setEnabled(False)
        self.prog_bar.show(); self.prog_bar.setRange(0, params["NPT"])
        self._set_status(t("status_running"))
        self.sim_thread = SimThread(params)
        self.sim_thread.progress.connect(self._on_progress)
        self.sim_thread.finished.connect(self._on_done)
        self.sim_thread.start()

    def _on_progress(self, step, total, msg):
        self.prog_bar.setMaximum(total); self.prog_bar.setValue(step % (total+1))
        self._set_status(msg)

    def _on_done(self, ok, msg):
        self.prog_bar.hide(); self.btn_run.setEnabled(True)
        if not ok:
            self._set_status(f"Error: {msg}")
            QMessageBox.critical(self, "Error", msg); return
        self._set_status(t("status_done"))
        self.run_dir = WORKSPACE / "run"
        p = self.sim_params
        # Snapshots
        self.snapshots = load_all_snapshots(self.run_dir, p["Nx"], p["Nz"])
        if self.snapshots:
            self.slider_snap.setMaximum(len(self.snapshots)-1)
            self.slider_snap.setValue(0); self.snap_idx = 0
            self._draw_snap(0)
        # Seismogram
        seis = load_sismogram(self.run_dir, p["Nx"], p["NPT"])
        if seis is not None:
            self._seis_data = seis; self._seis_dt = p["dt"]; self._seis_dx = p["dx"]
            self._replot_seis()
            self.tabs.setCurrentIndex(2)
        # RTM available
        rtm_data = load_rtm(self.run_dir, p["Nx"], p["Nz"])
        if rtm_data is not None:
            self._rtm_data = rtm_data
            self.btn_rtm.setEnabled(True)

    # ── RTM ───────────────────────────────────────────────────────────────────
    def _show_rtm(self):
        if self._rtm_data is None: return
        self._replot_rtm()
        self.tabs.setCurrentIndex(3)
        self._set_status(t("status_rtm_done"))

    def _replot_rtm(self):
        if self._rtm_data is None: return
        p = self.sim_params
        self.canvas_rtm.plot_rtm(
            self._rtm_data, p.get("dx",10), p.get("dz",10),
            cmap=self.cmb_cmap_rtm.currentText(),
            clip_pct=self.slider_clip_rtm.value())

    # ── SEISMOGRAM ────────────────────────────────────────────────────────────
    def _replot_seis(self):
        if self._seis_data is None: return
        styles = ["both","wiggle","image"]
        self.canvas_seis.plot_seismogram(
            self._seis_data, self._seis_dt, self._seis_dx,
            clip_pct=self.slider_clip_seis.value(),
            style=styles[self.cmb_seis_mode.currentIndex()])

    # ── SNAPSHOTS ─────────────────────────────────────────────────────────────
    def _draw_snap(self, idx):
        if not self.snapshots: return
        p = self.sim_params
        t_val = (idx+1) * p.get("isnap",1) * p.get("dt",0.001)
        self.canvas_snap.plot_snapshot(
            self.snapshots[idx], p.get("dx",10), p.get("dz",10),
            t_val, cmap=self.cmb_cmap_snap.currentText(),
            clip_pct=self.slider_clip.value())
        n = len(self.snapshots)
        self.lbl_snap_info.setText(
            f"{t('msg_snap')} {idx+1} {t('msg_of')} {n}  t={t_val:.4f}s")

    def _redraw_snap(self): self._draw_snap(self.snap_idx)
    def _snap_goto(self, v): self.snap_idx=v; self._draw_snap(v)
    def _snap_prev(self):
        if self.snapshots:
            self.snap_idx=max(0,self.snap_idx-1); self.slider_snap.setValue(self.snap_idx)
    def _snap_next_btn(self):
        if self.snapshots:
            self.snap_idx=min(len(self.snapshots)-1,self.snap_idx+1); self.slider_snap.setValue(self.snap_idx)
    def _snap_next(self):
        if not self.snapshots: return
        self.snap_idx=(self.snap_idx+1)%len(self.snapshots); self.slider_snap.setValue(self.snap_idx)
    def _snap_toggle(self):
        if self.snap_timer.isActive():
            self.snap_timer.stop(); self.btn_play_snap.setText(t("btn_play"))
        else:
            self.snap_timer.start(1000//max(1,self.spin_fps.value()))
            self.btn_play_snap.setText(t("btn_pause"))

# ── ENTRY POINT ────────────────────────────────────────────────────────────────
def main():
    app = QApplication(sys.argv)
    app.setFont(QFont("Inter", 12))
    win = UkhuLab()
    win.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
