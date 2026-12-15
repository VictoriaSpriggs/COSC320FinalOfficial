# COSC 320 Fall 2026 Final Project — Baltimore Transportation Network Analysis

- **Repository URL:** `https://github.com/COSC-320/Fall2026-TeamXX`
- **Results Manifest:** `results/manifest.json`
- **Author:** Victoria Marie Spriggs

## Setup & Execution

```bash
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python build_results.py
pytest -v > tests/logs/pytest_run.log 2>&1
python run_app.py
```
