# Changelog

All notable changes to UkhuLab are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
Version numbers follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.1.0] — 2025-05-16

### Added
- **Dynamic N-layer models**: the 2-layer and 3-layer model panels now support adding
  and removing layers at will (minimum 2, no maximum). Each layer gets its own velocity
  spin-box. The preview canvas updates in real time.
- **Multi-dome support**: the High-Velocity Dome model panel now shows a list of
  dome cards. Each dome has independent velocity, center X (%), center Z (%),
  and radius (%) controls. Domes can be added or removed freely (minimum 1).
- `make_nlayers()` function in `core/models.py` — builds an N-layer model with
  equal-thickness horizontal layers from a velocity list.
- `make_multidome()` function in `core/models.py` — builds a multi-body velocity
  model from a list of dome parameter dicts.
- `build_model()` now recognizes `_layer_velocities` and `_domes` special keys in
  the params dict to dispatch to the new model builders.
- `DomeCard` and `DomeListWidget` Qt widgets in `ui/gallery.py`.
- `LayerListWidget` Qt widget in `ui/gallery.py`.

### Changed
- `ModelGallery._collect_params()` unified to handle standard, variable-layer,
  and multi-dome parameter modes.
- `ModelGallery.get_result()` now passes `Nx`/`Nz` to `_collect_params` so dome
  percentage coordinates are correctly scaled to grid pixels.
- Parameter panel wrapped in a `QScrollArea` to accommodate tall layer/dome lists.

### Fixed
- Preview canvas was not updating after adding/removing layers or domes.

---

## [1.0.0] — 2025-05-14

### Added
- Initial public release.
- Desktop GUI (PyQt6) with Model Gallery dialog.
- Six geological model archetypes: 2-layer, 3-layer, High-Velocity Dome,
  Anticline, Normal Fault, Velocity Gradient.
- Fortran 90 acoustic FDTD engine (`Principal.f90`, `Modulos.f90`).
- In-app Fortran compilation via **Compile Fortran** button.
- **FDTD 2D** tab: Model viewer, Wavefield animation, Seismogram (wiggle /
  density / combined), RTM image.
- Ricker wavelet source, configurable frequency and amplitude.
- CFL condition display with auto-computed maximum stable `dt`.
- Snapshot export to binary `.bin` files.
- RTM imaging condition: zero-lag cross-correlation of forward and
  back-propagated wavefields.
- Colormap picker for RTM and wavefield views (RdBu_r, gray, seismic,
  inferno, viridis, plasma, hot, jet, coolwarm).
- Clip percentage slider for amplitude normalization.
- Trilingual UI: English, Portuguese (Brazil), Spanish (Latin America).
- Estimated RAM display for RTM computation.
