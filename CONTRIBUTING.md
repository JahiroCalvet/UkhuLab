# Contributing to UkhuLab

Thank you for your interest in contributing! UkhuLab is an open educational project and welcomes improvements from the geophysics and scientific Python communities.

---

## Ways to Contribute

- **Bug reports** — open an Issue describing the problem, steps to reproduce, and your OS/Python version
- **Feature requests** — open an Issue with a clear description of the use case
- **Code contributions** — fork the repo, make changes in a branch, and open a Pull Request
- **Documentation** — improve the README, TUTORIAL, or code docstrings
- **New geological models** — add a new model generator to `core/models.py`

---

## Development Setup

```bash
git clone https://github.com/JahiroCalvet/ukhulab.git
cd ukhulab

python3 -m venv ukhulab-env
source ukhulab-env/bin/activate
pip install -r requirements.txt

python run.py
```

---

## Code Style

- Python code follows **PEP 8**. Line length ≤ 100 characters.
- Docstrings use Google style.
- Fortran code follows the existing indentation (2-space, uppercase keywords).
- New velocity model generators go in `core/models.py` and must be registered in `CATALOG`.
- New UI widgets go in `ui/gallery.py`.

---

## Adding a New Geological Model

1. Write a generator function `make_mymodel(Nx, Nz, ...)` in `core/models.py`
2. Add an entry to `CATALOG` with `id`, `name` (en/pt/es), `desc`, `params`, `defaults`, `fn`, and `fn_args`
3. Handle any new parameter keys in `build_model()` if needed
4. Test the thumbnail in the gallery and the full-resolution preview

---

## Pull Request Checklist

- [ ] Branch created from `main`
- [ ] Code runs without errors on Python 3.10+
- [ ] No hardcoded paths or user-specific settings
- [ ] New features documented in the PR description
- [ ] CHANGELOG entry added under `[Unreleased]`

---

## License

By contributing, you agree that your contributions will be licensed under the same
[MIT License with Attribution](LICENSE) that covers the project.
