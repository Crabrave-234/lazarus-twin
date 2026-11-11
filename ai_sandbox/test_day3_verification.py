"""
Automated Verification Suite for Day 3: sys_commands.py
Lazarus-Twin Digital Twin Engine
"""

import inspect
import subprocess
from typing import get_type_hints
import pytest

import sys_commands


def test_type_annotations_resolution():
    """Verify that type annotations resolve without NameError (PEP 649 compatibility)."""
    # In Python 3.14+, get_type_hints triggers evaluation of __annotations__
    hints_mem = get_type_hints(sys_commands.get_memory_summary)
    assert hints_mem is not None
    hints_disk = get_type_hints(sys_commands.get_disk_summary)
    assert hints_disk is not None


def test_run_command_successful_execution():
    """Verify run_command executes standard commands and returns CompletedProcess."""
    res = sys_commands.run_command(["echo", "lazarus"])
    assert res is not None
    assert isinstance(res, subprocess.CompletedProcess)
    assert res.returncode == 0
    assert "lazarus" in res.stdout


def test_get_memory_summary():
    """Verify memory summary returns proper keys and positive integers."""
    mem = sys_commands.get_memory_summary()
    assert isinstance(mem, dict)
    expected_keys = {"total_mb", "used_mb", "free_mb", "available_mb"}
    assert expected_keys.issubset(mem.keys())
    for k in expected_keys:
        assert isinstance(mem[k], int)
        assert mem[k] >= 0


def test_get_disk_summary():
    """Verify disk summary returns proper keys."""
    disk = sys_commands.get_disk_summary("/")
    assert isinstance(disk, dict)
    for key in ["total_size", "used", "free", "used_percent"]:
        assert key in disk


def test_get_top_processes():
    """Verify get_top_processes returns header plus requested number of processes."""
    procs = sys_commands.get_top_processes(limit=3)
    assert isinstance(procs, list)
    assert len(procs) == 4  # Header + 3 processes
    assert "PID" in procs[0]
