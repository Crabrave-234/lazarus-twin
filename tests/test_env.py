"""
Unit tests for Lazarus-Twin environment integrity.
"""
import sys
import importlib.metadata
import pytest

def test_pep668_virtualenv_isolation():
    """Verify code runs inside an isolated virtual environment."""
    assert sys.prefix != sys.base_prefix, "Code is not executing inside a virtual environment!"

@pytest.mark.parametrize("pkg_name", [
    "psutil",
    "requests",
    "fastapi",
    "uvicorn",
    "pydantic",
    "pytest"
])
def test_phase1_package_installed(pkg_name):
    """Ensure core Phase 1 dependency is installed and resolvable."""
    version = importlib.metadata.version(pkg_name)
    assert version is not None, f"Package '{pkg_name}' could not be resolved."
