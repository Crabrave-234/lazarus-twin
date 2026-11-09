#!/usr/bin/env python3
"""
Lazarus-Twin: Day 1 Environment & PEP 668 Isolation Verifier
Validates virtual environment isolation, Arch Linux host environment, and core Phase 1 dependencies.
"""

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
    """Verifies that the script is running inside an isolated virtual environment (PEP 668 compliant)."""
    in_venv = sys.prefix != sys.base_prefix
    print(f"[*] Python Interpreter : {sys.executable}")
    print(f"[*] Base Prefix        : {sys.base_prefix}")
    print(f"[*] Active Prefix      : {sys.prefix}")
    
    if in_venv:
        print("[✓] PEP 668 Isolation  : Active (Isolated venv detected)")
        return True
    else:
        print("[✗] PEP 668 Isolation  : INACTIVE (Running on system Python - pacman collision risk!)")
        return False

def check_os() -> bool:
    """Confirms we are operating on an Arch Linux system."""
    arch_file = "/etc/arch-release"
    is_arch = os.path.exists(arch_file)
    os_name = platform.platform()
    print(f"[*] Platform           : {os_name}")
    if is_arch:
        print("[✓] Arch Linux Target  : Verified (/etc/arch-release present)")
        return True
    else:
        print("[!] Arch Linux Target  : Not detected (Running on non-Arch host)")
        return False

def check_dependencies() -> bool:
    """Verifies that all Phase 1 packages are installed in the venv."""
    print("\n--- Phase 1 Dependencies ---")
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
    print("=" * 55)
    print("   LAZARUS-TWIN : DAY 1 ENVIRONMENT VERIFICATION")
    print("=" * 55)
    
    venv_ok = check_virtual_env()
    os_ok = check_os()
    deps_ok = check_dependencies()
    
    print("\n" + "=" * 55)
    if venv_ok and deps_ok:
        print("  STATUS: DAY 1 VERIFICATION PASSED [READY FOR DAY 2]")
        print("=" * 55)
        sys.exit(0)
    else:
        print("  STATUS: VERIFICATION FAILED - Review errors above")
        print("=" * 55)
        sys.exit(1)

if __name__ == "__main__":
    main()
