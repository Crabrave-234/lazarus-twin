#!/usr/bin/env python3
import sys
import os
import platform
import importlib.metadata

REQUIRED_PACKAGES = [
    "psutil",
    "requests",
    "fastapi",
    "uvicorn",
    "pydantic",
    "pytest",
]

def check_virtual_env() -> bool:
    in_venv = sys.prefix != sys.base_prefix
    print(f"Executable         : {sys.executable}")
    print(f"System Prefix      : {sys.base_prefix}")
    print(f"Current Prefix     : {sys.prefix}")

    if in_venv:
        print("--- Running Inside Venv ---")
        return True
    else:
        print("--- Running outside of Venv!!! ---")
        return False

def check_os() -> bool:
    os_name = platform.platform()
    print(f"Platform            : {os_name}")

def check_dependencies() -> bool:
    all_ok = True
    for pkg in REQUIRED_PACKAGES:
        try:
            ver = importlib.metadata.version(pkg)
            print(f"[✓] {pkg:<15} : v{ver}")
        except importlib.metadata.PackageNotFoundError:
            print(f"[✗] {pkg:<15} : NOT INSTALLED")
            all_ok = False
    return all_ok

def main():
    venv_ok = check_virtual_env()
    os_ok = check_os()
    deps_ok = check_dependencies()

if __name__ == "__main__":
    main()
