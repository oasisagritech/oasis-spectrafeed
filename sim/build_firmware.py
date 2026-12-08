"""Compile the SpectraFeed firmware for this PC, with a model of the AS7265x Triad.

    python sim/build_firmware.py        # prints the path of the built program

Uses g++ or clang++ when one is on PATH (Linux, macOS, CI), otherwise Microsoft Visual C++
found through vswhere (Windows with Visual Studio or its Build Tools).
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "firmware" / "host_main.cpp"
INCLUDE = HERE / "firmware" / "include"
FIRMWARE = HERE.parent / "hardware" / "head" / "head.ino"
BUILD = HERE / "build"


def _msvc_vcvars() -> Path | None:
    vswhere = Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / \
        "Microsoft Visual Studio" / "Installer" / "vswhere.exe"
    if not vswhere.exists():
        return None
    found = subprocess.run([str(vswhere), "-latest", "-products", "*", "-property", "installationPath"],
                           capture_output=True, text=True).stdout.strip()
    vcvars = Path(found) / "VC" / "Auxiliary" / "Build" / "vcvars64.bat" if found else None
    return vcvars if vcvars and vcvars.exists() else None


def build() -> Path:
    BUILD.mkdir(exist_ok=True)
    exe = BUILD / ("spectrafeed_host.exe" if os.name == "nt" else "spectrafeed_host")
    newest = max(p.stat().st_mtime for p in [SOURCE, FIRMWARE, *INCLUDE.iterdir()])
    if exe.exists() and exe.stat().st_mtime > newest:
        return exe
    gxx = shutil.which("g++") or shutil.which("clang++")
    if gxx:
        cmd = [gxx, "-std=c++17", "-O2", "-Wall", "-I", str(INCLUDE), str(SOURCE), "-o", str(exe)]
        result = subprocess.run(cmd, capture_output=True, text=True)
    else:
        vcvars = _msvc_vcvars()
        if not vcvars:
            sys.exit("No C++ compiler found: install g++/clang++ or Visual Studio Build Tools (C++).")
        with tempfile.NamedTemporaryFile("w", suffix=".bat", delete=False) as bat:
            bat.write(f'@call "{vcvars}" >nul\r\n'
                      f'@cl /nologo /EHsc /std:c++17 /O2 /W3 /I "{INCLUDE}" "{SOURCE}" '
                      f'/Fe:"{exe}" /Fo:"{BUILD}\\\\"\r\n')
        result = subprocess.run(["cmd", "/c", bat.name], capture_output=True, text=True)
        os.unlink(bat.name)
    if result.returncode != 0 or not exe.exists():
        sys.exit(f"Firmware build failed:\n{result.stdout}\n{result.stderr}")
    return exe


if __name__ == "__main__":
    print(build())
