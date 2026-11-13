import importlib.metadata
import platform
import sys
from typing import List

REQUIRED_PACKAGES: List[str] = [
    "psutil",
    "requests",
    "fastapi",
    "uvicorn",
    "pydantic",
    "pytest",
]

def check_virtual_env() -> bool:
    # PEP 668: verify we aren't running against the host Arch interpreter
    in_venv = sys.prefix != sys.base_prefix
    print(f"Python: {sys.executable}")
    print(f"Prefix: {sys.prefix}")
    if in_venv:
        print("[OK] Active virtual environment detected.")
        return True
    print("[WARN] Outside virtualenv! Run 'source venv/bin/activate'.")
    return False

def check_os() -> bool:
    print(f"Kernel/OS: {platform.platform()}")
    return True

def check_dependencies() -> bool:
    all_found = True
    print("\nPackage dependencies:")
    for pkg in REQUIRED_PACKAGES:
        try:
            ver = importlib.metadata.version(pkg)
            print(f"  {pkg:<12} -> {ver}")
        except importlib.metadata.PackageNotFoundError:
            print(f"  {pkg:<12} -> NOT INSTALLED")
            all_found = False
    return all_found

def main() -> int:
    venv_ok = check_virtual_env()
    check_os()
    deps_ok = check_dependencies()

    if not (venv_ok and deps_ok):
        print("\nEnvironment check: INCOMPLETE")
        return 1

    print("\nEnvironment check: READY")
    return 0

if __name__ == "__main__":
    sys.exit(main())
