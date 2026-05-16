"""
UkhuLab — Model Gallery Dialog
Visual picker for geological models.
"""
import sys
from pathlib import Path
import numpy as np

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QFrame, QScrollArea, QWidget,
    QDoubleSpinBox, QSpinBox, QGroupBox, QSizePolicy,
    QSplitter
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QPixmap, QImage, QPainter, QColor, QFont

import matplotlib
matplotlib.use("QtAgg")
import matplotlib.pyplot as plt
import matplotlib.cm as cm
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg

sys.path.insert(0, str(Path(__file__).parent.parent))
from core.models import CATALOG, build_model

LANG_CODE = "pt"

def set_gallery_lang(code):
    global LANG_CODE
    LANG_CODE = code

def _thumb(model_id, size=180):
    """Generate a small thumbnail numpy image for the model."""
    Nx, Nz = 80, 60
    params = {}
    for m in CATALOG:
        if m["id"] == model_id:
            params = m["defaults"].copy()
            break
    vel = build_model(model_id, params, Nx, Nz)
    mn, mx = vel.min(), vel.max()
    if mx > mn:
        arr = ((vel - mn) / (mx - mn) * 255).astype(np.uint8)
    else:
        arr = np.full((Nz, Nx), 128, dtype=np.uint8)
    colored = cm.jet(arr / 255.0)
    rgb = (colored[:, :, :3] * 255).astype(np.uint8)
    h, w = rgb.shape[:2]
    img = QImage(rgb.tobytes(), w, h, 3*w, QImage.Format.Format_RGB888)
    return QPixmap.fromImage(img).scaled(
        size, int(size * Nz / Nx),
        Qt.AspectRatioMode.IgnoreAspectRatio,
        Qt.TransformationMode.SmoothTransformation
    )


CARD_STYLE = """
QFrame#model_card {
    background: white;
    border: 2px solid #E8EAF2;
    border-radius: 14px;
    padding: 4px;
}
QFrame#model_card:hover {
    border-color: #6C3DE8;
    background: #FAFBFF;
}
QFrame#model_card[selected="true"] {
    border-color: #6C3DE8;
    border-width: 3px;
    background: #F0EBFF;
}
"""

DIALOG_STYLE = """
QDialog {
    background: #F8F9FC;
    font-family: 'Inter','Segoe UI',system-ui,sans-serif;
}
QLabel { color: #3D4254; font-size: 12px; }
QLabel#card_title {
    font-size: 13px; font-weight: 700; color: #1A1D2E;
}
QLabel#card_desc {
    font-size: 10px; color: #8B93A5;
}
QPushButton#btn_select {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 #6C3DE8, stop:1 #4B7BEC);
    color: white; border: none;
    border-radius: 9px; padding: 9px 24px;
    font-size: 13px; font-weight: 700;
    min-height: 38px;
}
QPushButton#btn_select:hover { background: #7B50EE; }
QPushButton#btn_select:disabled { background: #C5BEE8; }
QPushButton#btn_cancel {
    background: #F3F4F8; color: #5B6476;
    border: 1.5px solid #E2E5F0;
    border-radius: 9px; padding: 9px 20px;
    font-size: 12px; font-weight: 600;
}
QPushButton#btn_cancel:hover { background: #E8EAF2; }
QPushButton#btn_add {
    background: #EEF5FF; color: #4B7BEC;
    border: 1.5px solid #C3D7FA;
    border-radius: 7px; padding: 4px 10px;
    font-size: 11px; font-weight: 600;
    min-height: 26px;
}
QPushButton#btn_add:hover { background: #D8EAFF; }
QPushButton#btn_remove {
    background: #FFF0F0; color: #E05050;
    border: 1.5px solid #FACFCF;
    border-radius: 7px; padding: 4px 8px;
    font-size: 11px; font-weight: 700;
    min-height: 26px; max-width: 28px;
}
QPushButton#btn_remove:hover { background: #FFE0E0; }
QDoubleSpinBox, QSpinBox {
    background: #F3F4F8; border: 1.5px solid #E2E5F0;
    border-radius: 7px; padding: 5px 8px;
    font-size: 12px; color: #1A1D2E; min-height: 28px;
}
QDoubleSpinBox:focus, QSpinBox:focus { border-color: #6C3DE8; }
QGroupBox {
    font-weight: 600; font-size: 11px; color: #8B93A5;
    border: 1px solid #E8EAF2; border-radius: 10px;
    margin-top: 16px; padding: 12px 10px 8px 10px;
    background: white;
}
QGroupBox::title {
    subcontrol-origin: margin; left: 10px;
    padding: 0 6px; color: #8B93A5;
    font-size: 10px; text-transform: uppercase; letter-spacing: 0.8px;
}
QFrame#dome_card {
    background: #F8F9FC;
    border: 1.5px solid #E2E5F0;
    border-radius: 8px;
    padding: 4px;
}
"""

LABELS = {
    "pt": {
        "title": "Escolha o Modelo Geológico",
        "subtitle": "Clique em um modelo para selecioná-lo, depois ajuste os parâmetros.",
        "grp_vel": "Velocidades (m/s)",
        "grp_grid": "Grade",
        "lbl_nx": "Nx", "lbl_nz": "Nz",
        "lbl_dx": "dx (m)", "lbl_dz": "dz (m)",
        "btn_ok": "✓  Usar este modelo",
        "btn_cancel": "Cancelar",
        "selected": "Selecionado",
        "btn_add_layer": "+ Adicionar camada",
        "btn_remove": "✕",
        "layer_n": "Camada {}",
        "grp_domes": "Domos",
        "btn_add_dome": "+ Adicionar domo",
        "dome_n": "Domo {}",
        "lbl_vbg": "V fundo (m/s)",
        "lbl_vdome": "V domo (m/s)",
        "lbl_cx": "Centro X (%)",
        "lbl_cz": "Centro Z (%)",
        "lbl_radius": "Raio (%)",
    },
    "en": {
        "title": "Choose Geological Model",
        "subtitle": "Click a model to select it, then adjust its parameters.",
        "grp_vel": "Velocities (m/s)",
        "grp_grid": "Grid",
        "lbl_nx": "Nx", "lbl_nz": "Nz",
        "lbl_dx": "dx (m)", "lbl_dz": "dz (m)",
        "btn_ok": "✓  Use this model",
        "btn_cancel": "Cancel",
        "selected": "Selected",
        "btn_add_layer": "+ Add layer",
        "btn_remove": "✕",
        "layer_n": "Layer {}",
        "grp_domes": "Domes",
        "btn_add_dome": "+ Add dome",
        "dome_n": "Dome {}",
        "lbl_vbg": "V background",
        "lbl_vdome": "V dome (m/s)",
        "lbl_cx": "Center X (%)",
        "lbl_cz": "Center Z (%)",
        "lbl_radius": "Radius (%)",
    },
    "es": {
        "title": "Elegir Modelo Geológico",
        "subtitle": "Haga clic en un modelo para seleccionarlo y ajuste los parámetros.",
        "grp_vel": "Velocidades (m/s)",
        "grp_grid": "Grilla",
        "lbl_nx": "Nx", "lbl_nz": "Nz",
        "lbl_dx": "dx (m)", "lbl_dz": "dz (m)",
        "btn_ok": "✓  Usar este modelo",
        "btn_cancel": "Cancelar",
        "selected": "Seleccionado",
        "btn_add_layer": "+ Agregar capa",
        "btn_remove": "✕",
        "layer_n": "Capa {}",
        "grp_domes": "Domos",
        "btn_add_dome": "+ Agregar domo",
        "dome_n": "Domo {}",
        "lbl_vbg": "V fondo (m/s)",
        "lbl_vdome": "V domo (m/s)",
        "lbl_cx": "Centro X (%)",
        "lbl_cz": "Centro Z (%)",
        "lbl_radius": "Radio (%)",
    },
}

VEL_LABELS = {
    "v1":    {"pt":"V1 (m/s)", "en":"V1 (m/s)", "es":"V1 (m/s)"},
    "v2":    {"pt":"V2 (m/s)", "en":"V2 (m/s)", "es":"V2 (m/s)"},
    "v3":    {"pt":"V3 (m/s)", "en":"V3 (m/s)", "es":"V3 (m/s)"},
    "v_bg":  {"pt":"V fundo (m/s)", "en":"V background", "es":"V fondo"},
    "v_dome":{"pt":"V domo (m/s)", "en":"V dome", "es":"V domo"},
    "v_top": {"pt":"V topo (m/s)", "en":"V top", "es":"V tope"},
    "v_bot": {"pt":"V base (m/s)", "en":"V base", "es":"V base"},
}


class ModelCard(QFrame):
    clicked = pyqtSignal(str)

    def __init__(self, model_def, lang):
        super().__init__()
        self.model_id = model_def["id"]
        self.setObjectName("model_card")
        self.setStyleSheet(CARD_STYLE)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedWidth(200)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(10, 10, 10, 10)
        lay.setSpacing(6)

        thumb_lbl = QLabel()
        pix = _thumb(model_def["id"], size=180)
        thumb_lbl.setPixmap(pix)
        thumb_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        thumb_lbl.setStyleSheet("border-radius:8px;")
        lay.addWidget(thumb_lbl)

        name_lbl = QLabel(model_def["name"].get(lang, model_def["name"]["en"]))
        name_lbl.setObjectName("card_title")
        name_lbl.setWordWrap(True)
        name_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(name_lbl)

        desc_lbl = QLabel(model_def["desc"].get(lang, model_def["desc"]["en"]))
        desc_lbl.setObjectName("card_desc")
        desc_lbl.setWordWrap(True)
        desc_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(desc_lbl)

    def mousePressEvent(self, event):
        self.clicked.emit(self.model_id)

    def set_selected(self, selected: bool):
        self.setProperty("selected", "true" if selected else "false")
        self.setStyleSheet(CARD_STYLE)


# ─────────────────────────────────────────────────────────────────────────────
# Dynamic-layers panel
# ─────────────────────────────────────────────────────────────────────────────

class LayerListWidget(QWidget):
    """
    Shows one spin-box per layer with +/– controls.
    Emits changed() whenever any value changes.
    """
    changed = pyqtSignal()

    def __init__(self, initial_velocities, lang, parent=None):
        super().__init__(parent)
        self.lang = lang
        self.L    = LABELS.get(lang, LABELS["en"])
        self._spins = []          # list of QDoubleSpinBox
        self._rows  = []          # list of QWidget row

        self._outer = QVBoxLayout(self)
        self._outer.setContentsMargins(0, 0, 0, 0)
        self._outer.setSpacing(4)

        self._list_lay = QVBoxLayout()
        self._list_lay.setSpacing(4)
        self._outer.addLayout(self._list_lay)

        btn_add = QPushButton(self.L["btn_add_layer"])
        btn_add.setObjectName("btn_add")
        btn_add.clicked.connect(self._add_layer)
        self._outer.addWidget(btn_add)

        for v in initial_velocities:
            self._append_row(v)

    def _append_row(self, value=2000.0):
        idx   = len(self._spins)
        row_w = QWidget()
        row_l = QHBoxLayout(row_w)
        row_l.setContentsMargins(0, 0, 0, 0)
        row_l.setSpacing(4)

        lbl = QLabel(self.L["layer_n"].format(idx + 1))
        lbl.setFixedWidth(64)
        spin = QDoubleSpinBox()
        spin.setRange(100, 10000)
        spin.setSingleStep(100)
        spin.setSuffix(" m/s")
        spin.setValue(value)
        spin.valueChanged.connect(self.changed.emit)

        btn_rm = QPushButton(self.L["btn_remove"])
        btn_rm.setObjectName("btn_remove")
        btn_rm.setFixedWidth(28)
        btn_rm.clicked.connect(lambda _, w=row_w: self._remove_row(w))

        row_l.addWidget(lbl)
        row_l.addWidget(spin, 1)
        row_l.addWidget(btn_rm)

        self._list_lay.addWidget(row_w)
        self._spins.append(spin)
        self._rows.append(row_w)

    def _add_layer(self):
        last_v = self._spins[-1].value() + 500 if self._spins else 1500.0
        self._append_row(last_v)
        self._relabel()
        self.changed.emit()

    def _remove_row(self, row_w):
        if len(self._spins) <= 2:   # keep minimum 2 layers
            return
        idx = self._rows.index(row_w)
        self._list_lay.removeWidget(row_w)
        row_w.deleteLater()
        self._spins.pop(idx)
        self._rows.pop(idx)
        self._relabel()
        self.changed.emit()

    def _relabel(self):
        for i, row_w in enumerate(self._rows):
            lbl = row_w.layout().itemAt(0).widget()
            lbl.setText(self.L["layer_n"].format(i + 1))

    def velocities(self):
        return [s.value() for s in self._spins]


# ─────────────────────────────────────────────────────────────────────────────
# Multi-dome panel
# ─────────────────────────────────────────────────────────────────────────────

class DomeCard(QFrame):
    """Compact card for one dome: V_dome, cx%, cz%, radius%."""
    changed = pyqtSignal()
    remove_requested = pyqtSignal(object)

    def __init__(self, index, lang, defaults=None, parent=None):
        super().__init__(parent)
        self.setObjectName("dome_card")
        self.setStyleSheet(DIALOG_STYLE)
        self.lang = lang
        L = LABELS.get(lang, LABELS["en"])

        lay = QVBoxLayout(self)
        lay.setContentsMargins(8, 6, 8, 6)
        lay.setSpacing(4)

        # Header row: title + remove button
        hdr = QHBoxLayout()
        title = QLabel(L["dome_n"].format(index))
        title.setStyleSheet("font-weight:700;font-size:11px;color:#3D4254;")
        self._title_lbl = title
        btn_rm = QPushButton(L["btn_remove"])
        btn_rm.setObjectName("btn_remove")
        btn_rm.setFixedWidth(28)
        btn_rm.clicked.connect(lambda: self.remove_requested.emit(self))
        hdr.addWidget(title)
        hdr.addStretch()
        hdr.addWidget(btn_rm)
        lay.addLayout(hdr)

        # Spin-box grid
        grid = QGridLayout()
        grid.setSpacing(4)
        grid.setContentsMargins(0, 0, 0, 0)

        d = defaults or {}

        self.spin_vdome  = self._make_vel_spin(d.get("v_dome", 3500.0))
        self.spin_cx     = self._make_pct_spin(d.get("cx_pct",  50.0))
        self.spin_cz     = self._make_pct_spin(d.get("cz_pct",  55.0))
        self.spin_radius = self._make_pct_spin(d.get("radius_pct", 15.0))

        for spin in (self.spin_vdome, self.spin_cx, self.spin_cz, self.spin_radius):
            spin.valueChanged.connect(self.changed.emit)

        rows = [
            (L["lbl_vdome"], self.spin_vdome),
            (L["lbl_cx"],    self.spin_cx),
            (L["lbl_cz"],    self.spin_cz),
            (L["lbl_radius"],self.spin_radius),
        ]
        for r, (txt, spin) in enumerate(rows):
            lbl = QLabel(txt)
            lbl.setStyleSheet("font-size:11px;color:#5B6476;")
            grid.addWidget(lbl,  r, 0)
            grid.addWidget(spin, r, 1)

        lay.addLayout(grid)

    def _make_vel_spin(self, val):
        s = QDoubleSpinBox()
        s.setRange(100, 10000)
        s.setSingleStep(100)
        s.setSuffix(" m/s")
        s.setValue(val)
        return s

    def _make_pct_spin(self, val):
        s = QDoubleSpinBox()
        s.setRange(1, 99)
        s.setSingleStep(1)
        s.setDecimals(1)
        s.setSuffix(" %")
        s.setValue(val)
        return s

    def set_index(self, idx):
        L = LABELS.get(self.lang, LABELS["en"])
        self._title_lbl.setText(L["dome_n"].format(idx))

    def dome_params(self, Nx, Nz):
        """Return dict with absolute pixel values for make_multidome."""
        return {
            "v_dome": self.spin_vdome.value(),
            "cx":     int(round(self.spin_cx.value()    / 100.0 * Nx)),
            "cz":     int(round(self.spin_cz.value()    / 100.0 * Nz)),
            "radius": int(round(self.spin_radius.value()/ 100.0 * min(Nx, Nz))),
        }


class DomeListWidget(QWidget):
    """Shows a stack of DomeCards with an '+ Add dome' button."""
    changed = pyqtSignal()

    def __init__(self, lang, parent=None):
        super().__init__(parent)
        self.lang   = lang
        self.L      = LABELS.get(lang, LABELS["en"])
        self._cards = []

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(6)

        self._list_lay = QVBoxLayout()
        self._list_lay.setSpacing(6)
        outer.addLayout(self._list_lay)

        btn_add = QPushButton(self.L["btn_add_dome"])
        btn_add.setObjectName("btn_add")
        btn_add.clicked.connect(self._add_dome)
        outer.addWidget(btn_add)

        # Start with one dome
        self._add_dome()

    def _add_dome(self):
        idx  = len(self._cards) + 1
        # Stagger default positions so domes don't overlap
        offset = (idx - 1) * 20
        defaults = {
            "cx_pct":     min(50 + offset, 85),
            "cz_pct":     min(55 + offset, 85),
            "radius_pct": 15,
            "v_dome":     3500.0,
        }
        card = DomeCard(idx, self.lang, defaults)
        card.changed.connect(self.changed.emit)
        card.remove_requested.connect(self._remove_card)
        self._list_lay.addWidget(card)
        self._cards.append(card)
        self.changed.emit()

    def _remove_card(self, card):
        if len(self._cards) <= 1:
            return
        self._list_lay.removeWidget(card)
        card.deleteLater()
        self._cards.remove(card)
        for i, c in enumerate(self._cards):
            c.set_index(i + 1)
        self.changed.emit()

    def dome_params_list(self, Nx, Nz):
        return [c.dome_params(Nx, Nz) for c in self._cards]


# ─────────────────────────────────────────────────────────────────────────────
# Main gallery dialog
# ─────────────────────────────────────────────────────────────────────────────

class ModelGallery(QDialog):
    """
    Modal dialog showing all geological models as clickable image cards.
    Returns selected model_id, params dict, and grid settings.
    """

    def __init__(self, parent=None, lang="pt"):
        super().__init__(parent)
        self.lang = lang
        self.L = LABELS.get(lang, LABELS["en"])
        self.selected_id  = None
        self.selected_def = None
        self.cards        = {}
        self.param_spins  = {}

        # Special-mode widgets (only one is active at a time)
        self._layer_widget = None   # LayerListWidget
        self._dome_widget  = None   # DomeListWidget
        self._vbg_spin     = None   # QDoubleSpinBox for dome background

        self.setWindowTitle(self.L["title"])
        self.setMinimumSize(920, 660)
        self.resize(1000, 720)
        self.setStyleSheet(DIALOG_STYLE)
        self._build()

        if CATALOG:
            self._select(CATALOG[0]["id"])

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(14)

        title = QLabel(self.L["title"])
        title.setStyleSheet("font-size:18px;font-weight:800;color:#1A1D2E;")
        root.addWidget(title)

        sub = QLabel(self.L["subtitle"])
        sub.setStyleSheet("font-size:12px;color:#8B93A5;")
        root.addWidget(sub)

        body = QHBoxLayout()
        body.setSpacing(18)
        root.addLayout(body, 1)

        # ── Gallery ───────────────────────────────────────────────────────────
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("QScrollArea{border:none;background:transparent;}")

        gallery_w = QWidget()
        gallery_w.setStyleSheet("background:transparent;")
        grid = QGridLayout(gallery_w)
        grid.setSpacing(14)
        grid.setContentsMargins(4, 4, 4, 4)

        cols = 3
        for i, m in enumerate(CATALOG):
            card = ModelCard(m, self.lang)
            card.clicked.connect(self._select)
            self.cards[m["id"]] = card
            grid.addWidget(card, i // cols, i % cols)

        scroll.setWidget(gallery_w)
        body.addWidget(scroll, 3)

        # ── Params panel ──────────────────────────────────────────────────────
        params_outer = QWidget()
        params_outer.setFixedWidth(260)
        self._params_lay = QVBoxLayout(params_outer)
        self._params_lay.setContentsMargins(0, 0, 0, 0)
        self._params_lay.setSpacing(10)

        # Preview canvas
        self.preview_canvas = FigureCanvasQTAgg(
            Figure(figsize=(3, 2.2), facecolor="white"))
        self.preview_canvas.setFixedHeight(170)
        self._params_lay.addWidget(self.preview_canvas)

        # Scroll area for the dynamic parameter section
        self._param_scroll = QScrollArea()
        self._param_scroll.setWidgetResizable(True)
        self._param_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._param_scroll.setStyleSheet(
            "QScrollArea{border:none;background:transparent;}")
        self._params_lay.addWidget(self._param_scroll, 1)

        # Grid group (always visible)
        grp_grid = QGroupBox(self.L["grp_grid"])
        gl = QGridLayout(grp_grid)
        gl.setSpacing(6)

        self.spin_nx = QSpinBox(); self.spin_nx.setRange(20,1000); self.spin_nx.setValue(121)
        self.spin_nz = QSpinBox(); self.spin_nz.setRange(20,1000); self.spin_nz.setValue(121)
        self.spin_dx = QDoubleSpinBox(); self.spin_dx.setRange(0.1,1000); self.spin_dx.setValue(10); self.spin_dx.setSuffix(" m")
        self.spin_dz = QDoubleSpinBox(); self.spin_dz.setRange(0.1,1000); self.spin_dz.setValue(10); self.spin_dz.setSuffix(" m")

        gl.addWidget(QLabel(self.L["lbl_nx"]), 0, 0); gl.addWidget(self.spin_nx, 0, 1)
        gl.addWidget(QLabel(self.L["lbl_nz"]), 1, 0); gl.addWidget(self.spin_nz, 1, 1)
        gl.addWidget(QLabel(self.L["lbl_dx"]), 2, 0); gl.addWidget(self.spin_dx, 2, 1)
        gl.addWidget(QLabel(self.L["lbl_dz"]), 3, 0); gl.addWidget(self.spin_dz, 3, 1)
        self._params_lay.addWidget(grp_grid)

        body.addWidget(params_outer)

        # ── Buttons ───────────────────────────────────────────────────────────
        btn_row = QHBoxLayout()
        self.btn_ok = QPushButton(self.L["btn_ok"])
        self.btn_ok.setObjectName("btn_select")
        self.btn_ok.clicked.connect(self.accept)
        self.btn_ok.setEnabled(False)

        btn_cancel = QPushButton(self.L["btn_cancel"])
        btn_cancel.setObjectName("btn_cancel")
        btn_cancel.clicked.connect(self.reject)

        btn_row.addStretch()
        btn_row.addWidget(btn_cancel)
        btn_row.addWidget(self.btn_ok)
        root.addLayout(btn_row)

    # ── helper to replace scroll content ─────────────────────────────────────

    def _set_scroll_widget(self, w):
        self._param_scroll.setWidget(w)

    # ── selection ─────────────────────────────────────────────────────────────

    def _select(self, model_id):
        for cid, card in self.cards.items():
            card.set_selected(cid == model_id)

        self.selected_id = model_id
        for m in CATALOG:
            if m["id"] == model_id:
                self.selected_def = m
                break

        self._layer_widget = None
        self._dome_widget  = None
        self._vbg_spin     = None

        if self.selected_def.get("variable_layers"):
            self._build_layer_params()
        elif self.selected_def.get("multi_dome"):
            self._build_dome_params()
        else:
            self._build_standard_vel_params()

        self._update_preview()
        self.btn_ok.setEnabled(True)

    # ── standard velocity params (no special UI) ──────────────────────────────

    def _build_standard_vel_params(self):
        self.param_spins.clear()
        container = QWidget()
        container.setStyleSheet("background:transparent;")
        lay = QVBoxLayout(container)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        grp = QGroupBox(self.L["grp_vel"])
        vel_lay = QVBoxLayout(grp)
        vel_lay.setSpacing(6)

        for pname in self.selected_def["params"]:
            row = QHBoxLayout()
            lbl_text = VEL_LABELS.get(pname, {}).get(self.lang, pname)
            lbl  = QLabel(lbl_text)
            spin = QDoubleSpinBox()
            spin.setRange(100, 10000)
            spin.setSingleStep(100)
            spin.setSuffix(" m/s")
            spin.setValue(self.selected_def["defaults"].get(pname, 1500))
            spin.valueChanged.connect(self._update_preview)
            row.addWidget(lbl)
            row.addWidget(spin)
            vel_lay.addLayout(row)
            self.param_spins[pname] = spin

        lay.addWidget(grp)
        lay.addStretch()
        self._set_scroll_widget(container)

    # ── variable-layer params ─────────────────────────────────────────────────

    def _build_layer_params(self):
        self.param_spins.clear()

        # Seed velocities from the model defaults
        defs   = self.selected_def["defaults"]
        init_v = [defs[k] for k in sorted(defs.keys()) if k.startswith("v")]
        if len(init_v) < 2:
            init_v = [1500.0, 2500.0]

        container = QWidget()
        container.setStyleSheet("background:transparent;")
        lay = QVBoxLayout(container)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        grp = QGroupBox(self.L["grp_vel"])
        grp_lay = QVBoxLayout(grp)
        grp_lay.setContentsMargins(6, 8, 6, 6)

        self._layer_widget = LayerListWidget(init_v, self.lang)
        self._layer_widget.changed.connect(self._update_preview)
        grp_lay.addWidget(self._layer_widget)

        lay.addWidget(grp)
        lay.addStretch()
        self._set_scroll_widget(container)

    # ── multi-dome params ─────────────────────────────────────────────────────

    def _build_dome_params(self):
        self.param_spins.clear()

        container = QWidget()
        container.setStyleSheet("background:transparent;")
        lay = QVBoxLayout(container)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        # Background velocity
        grp_bg = QGroupBox(self.L["grp_vel"])
        bg_lay = QHBoxLayout(grp_bg)
        bg_lay.setSpacing(6)
        lbl_bg = QLabel(self.L["lbl_vbg"])
        self._vbg_spin = QDoubleSpinBox()
        self._vbg_spin.setRange(100, 10000)
        self._vbg_spin.setSingleStep(100)
        self._vbg_spin.setSuffix(" m/s")
        self._vbg_spin.setValue(
            self.selected_def["defaults"].get("v_bg", 1500.0))
        self._vbg_spin.valueChanged.connect(self._update_preview)
        bg_lay.addWidget(lbl_bg)
        bg_lay.addWidget(self._vbg_spin)
        lay.addWidget(grp_bg)

        # Dome list
        grp_domes = QGroupBox(self.L["grp_domes"])
        dome_lay = QVBoxLayout(grp_domes)
        dome_lay.setContentsMargins(6, 8, 6, 6)

        self._dome_widget = DomeListWidget(self.lang)
        self._dome_widget.changed.connect(self._update_preview)
        dome_lay.addWidget(self._dome_widget)
        lay.addWidget(grp_domes)

        lay.addStretch()
        self._set_scroll_widget(container)

    # ── preview ───────────────────────────────────────────────────────────────

    def _update_preview(self):
        if not self.selected_def:
            return

        Nx, Nz = 80, 60
        params  = self._collect_params(Nx, Nz)
        vel     = build_model(self.selected_id, params, Nx, Nz)

        fig = self.preview_canvas.figure
        fig.clear()
        ax  = fig.add_subplot(111)
        ax.imshow(vel, cmap="jet", aspect="auto")
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(
            self.selected_def["name"].get(self.lang, ""),
            fontsize=9, fontweight="bold", color="#1A1D2E", pad=4
        )
        fig.tight_layout(pad=0.3)
        self.preview_canvas.draw()

    # ── collect params for build_model ────────────────────────────────────────

    def _collect_params(self, Nx=121, Nz=121):
        """Build the params dict for build_model, handling all UI modes."""
        if self._layer_widget is not None:
            return {"_layer_velocities": self._layer_widget.velocities()}

        if self._dome_widget is not None:
            v_bg = self._vbg_spin.value() if self._vbg_spin else 1500.0
            return {
                "v_bg":  v_bg,
                "_domes": self._dome_widget.dome_params_list(Nx, Nz),
            }

        return {k: v.value() for k, v in self.param_spins.items()}

    # ── public result getter ──────────────────────────────────────────────────

    def get_result(self):
        """Return (model_id, params, Nx, Nz, dx, dz) after accept."""
        Nx = self.spin_nx.value()
        Nz = self.spin_nz.value()
        params = self._collect_params(Nx, Nz)
        return (
            self.selected_id,
            params,
            Nx,
            Nz,
            self.spin_dx.value(),
            self.spin_dz.value(),
        )
