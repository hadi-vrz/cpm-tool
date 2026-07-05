"""
cpm — a tiny custom package manager wrapper for Python projects.

Automates: venv creation/activation-awareness, pip-tools bootstrap,
requirements.in/.txt maintenance, and package installs.

This is a Python port of the original cpm.sh bash script, packaged so it
can be installed with `pip install cpm-tool` and run as `cpm` on any OS.
"""

from __future__ import annotations

import subprocess
import sys
import venv
from pathlib import Path

VENV_DIR = Path("venv")
REQ_IN = Path("requirements.in")
REQ_TXT = Path("requirements.txt")

HELP_TEXT = """\
📦 cpm — custom package manager for Python projects

Usage:
  cpm <package1> [package2] ...   Install package(s) and pin them in requirements.in
  cpm -r, --refresh               Rebuild requirements.in/.txt from current environment
  cpm -i, --install               Install everything from requirements.txt
  cpm -h, --help                  Show this help message
"""


def venv_python() -> Path:
    """Path to the python executable inside the local venv."""
    if sys.platform == "win32":
        return VENV_DIR / "Scripts" / "python.exe"
    return VENV_DIR / "bin" / "python"


def run(cmd: list[str], **kwargs) -> subprocess.CompletedProcess:
    print(f"$ {' '.join(cmd)}")
    return subprocess.run(cmd, check=True, **kwargs)


def ensure_venv() -> None:
    if not VENV_DIR.exists():
        print(f"😈 Virtual environment not found. Creating {VENV_DIR}...")
        venv.EnvBuilder(with_pip=True).create(VENV_DIR)
    else:
        print(f"🔗 Using existing virtual environment: {VENV_DIR}")


def ensure_pip_tools() -> None:
    py = str(venv_python())
    result = subprocess.run(
        [py, "-m", "pip", "show", "pip-tools"], capture_output=True
    )
    if result.returncode != 0:
        print("🛠 pip-tools not found. Installing...")
        run([py, "-m", "pip", "install", "pip-tools"])


def pip_compile() -> None:
    py = str(venv_python())
    run([py, "-m", "piptools", "compile", str(REQ_IN)])


def freeze(py: str) -> list[str]:
    result = subprocess.run(
        [py, "-m", "pip", "freeze"], capture_output=True, text=True, check=True
    )
    return result.stdout.splitlines()


def cmd_refresh() -> None:
    ensure_venv()
    ensure_pip_tools()
    py = str(venv_python())

    top_level = subprocess.run(
        [py, "-m", "pip", "list", "--not-required", "--format=freeze"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()

    pkg_names = [line.split("==")[0] for line in top_level if "==" in line]
    all_freeze = freeze(py)

    lines = []
    for name in pkg_names:
        for f in all_freeze:
            if f.lower().startswith(name.lower() + "=="):
                lines.append(f)
                break

    print("🔄 Refreshing requirements.in from current environment...")
    REQ_IN.write_text("\n".join(sorted(lines, key=str.lower)) + "\n")
    print("✅ requirements.in updated")

    pip_compile()
    print("✅ requirements.txt compiled")


def cmd_install() -> None:
    ensure_venv()
    if not REQ_TXT.exists():
        print("⚠️  requirements.txt not found. Nothing to install.")
        return
    print("🔧 Installing packages from requirements.txt...")
    run([str(venv_python()), "-m", "pip", "install", "-r", str(REQ_TXT)])


def cmd_add(packages: list[str]) -> None:
    ensure_venv()
    ensure_pip_tools()
    py = str(venv_python())

    existing_in = REQ_IN.read_text().splitlines() if REQ_IN.exists() else []

    for package in packages:
        run([py, "-m", "pip", "install", package])

        pkg_name = package.split("=")[0].split("[")[0]
        exact = next(
            (f for f in freeze(py) if f.lower().startswith(pkg_name.lower() + "==")),
            None,
        )

        if not exact:
            print(f"⚠️  Could not find installed package: {package}")
            continue

        if any(
            line.lower().startswith(pkg_name.lower() + "==") for line in existing_in
        ):
            print(f"✔️  {pkg_name} already in requirements.in")
        else:
            with REQ_IN.open("a") as f:
                f.write(exact + "\n")
            existing_in.append(exact)
            print(f"➕ Added {exact} to requirements.in")

    pip_compile()


def main() -> None:
    args = sys.argv[1:]

    if not args or args[0] in ("-h", "--help"):
        print(HELP_TEXT)
        sys.exit(0 if args else 1)

    if args[0] in ("-r", "--refresh"):
        cmd_refresh()
        return

    if args[0] in ("-i", "--install"):
        cmd_install()
        return

    cmd_add(args)


if __name__ == "__main__":
    main()
