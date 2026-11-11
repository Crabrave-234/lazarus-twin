import sys
import importlib.metadata
import pytest

def virtualenv_isolation():
    assert sys.prefix != sys.base_prefix, "Code is not executing inside a virtual environment!"

@pytest.mark.parametrize("pkg_name", [
    "psutil",
    "requests",
    "fastapi",
    "uvicorn",
    "pydantic",
    "pytest"
])
def package_installed(pkg_name):
    version = importlib.metadata.version(pkg_name)
    assert version is not None, f"Package '{pkg_name}' could not be resolved."
