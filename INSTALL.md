# Installation Guide — UkhuLab

## Requirements

| Dependency | Version | Purpose |
|---|---|---|
| Python | ≥ 3.10 | Runtime |
| PyQt6 | ≥ 6.4 | Desktop GUI |
| NumPy | ≥ 1.24 | Array operations |
| Matplotlib | ≥ 3.7 | Visualization |
| SciPy | ≥ 1.10 | Signal processing |
| GFortran | any recent | Fortran 90 engine compilation |

---

## Linux (Debian / Ubuntu / Mint)

```bash
# 1. System packages
sudo apt update
sudo apt install python3 python3-pip python3-venv gfortran git

# 2. Clone the repository
git clone https://github.com/JahiroCalvet/ukhulab.git
cd ukhulab

# 3. Create and activate a virtual environment
python3 -m venv ukhulab-env
source ukhulab-env/bin/activate

# 4. Install Python dependencies
pip install -r requirements.txt

# 5. Run
python run.py
```

---

## Linux (Arch / CachyOS / Manjaro)

```bash
sudo pacman -S python python-pip gcc-fortran git

git clone https://github.com/JahiroCalvet/ukhulab.git
cd ukhulab

python -m venv ukhulab-env
source ukhulab-env/bin/activate   # bash/zsh
# or: source ukhulab-env/bin/activate.fish   # fish shell

pip install -r requirements.txt
python run.py
```

**fish shell alias (optional):**
```fish
alias ukhu="source /full/path/to/ukhulab/ukhulab-env/bin/activate.fish && cd /full/path/to/ukhulab && python run.py"
funcsave ukhu
```

---

## macOS

```bash
# 1. Install Homebrew if not already installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 2. Install dependencies
brew install python gcc git

# 3. Clone and set up
git clone https://github.com/JahiroCalvet/ukhulab.git
cd ukhulab

python3 -m venv ukhulab-env
source ukhulab-env/bin/activate

pip install -r requirements.txt
python run.py
```

> **Note for Apple Silicon (M1/M2/M3):** GFortran is included in the `gcc` Homebrew formula. No extra steps needed.

---

## Windows 10 / 11

```powershell
# 1. Install Python from https://python.org (check "Add to PATH")
# 2. Install Git from https://git-scm.com
# 3. Install GFortran via MSYS2 (https://www.msys2.org):
#    In MSYS2 terminal: pacman -S mingw-w64-x86_64-gcc-fortran
#    Add C:\msys64\mingw64\bin to your system PATH

# 4. In PowerShell or CMD:
git clone https://github.com/JahiroCalvet/ukhulab.git
cd ukhulab

python -m venv ukhulab-env
ukhulab-env\Scripts\activate

pip install -r requirements.txt
python run.py
```

---

## Using the Start Script (Linux / macOS)

A convenience script is provided that activates the virtual environment and launches the app:

```bash
chmod +x start.sh
./start.sh
```

Edit `start.sh` to point to your virtual environment path if needed.

---

## Compiling the Fortran Engine

The Fortran engine (`fortran/Principal.f90`) is compiled **inside the application** when you click the **Compile Fortran** button. The compiled binary is written to `workspace/ukhu_sim`.

If you prefer to compile manually:

```bash
gfortran -O3 -o workspace/ukhu_sim fortran/Modulos.f90 fortran/Principal.f90
```

---

## Troubleshooting

| Problem | Solution |
|---|---|
| `ModuleNotFoundError: PyQt6` | Run `pip install PyQt6` inside the virtual environment |
| `gfortran: command not found` | Install gfortran (see platform section above) |
| App opens but shows blank model | Click **Choose Model** and select a model first |
| Fortran compile error on macOS | Run `xcode-select --install` to install command-line tools |
| `xcb` platform plugin error (Linux) | Run `sudo apt install libxcb-xinerama0 libxcb-cursor0` |
