# cpm-tool

📦 A tiny custom package manager wrapper for Python projects.
Automates venv creation, `pip-tools` bootstrap, and `requirements.in` / `requirements.txt` maintenance.

## Installation

```bash
pip install cpm-tool
```

## Usage

```bash
cpm requests flask        # install package(s), pin them in requirements.in, recompile requirements.txt
cpm -r                    # or --refresh: rebuild requirements.in/.txt from the current venv
cpm -i                    # or --install: install everything from requirements.txt
cpm -h                    # or --help
```

`cpm` automatically creates a local `venv/` if one doesn't exist yet, and installs `pip-tools` into it the first time it's needed.

## License

MIT
