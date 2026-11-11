"""
Automated Verification Suite for Day 4: telemetry.py
Lazarus-Twin Digital Twin Engine
"""

from datetime import datetime
import pytest
import telemetry


def test_bytes_to_mb_conversion():
    """Verify bytes_to_mb converts raw bytes to megabytes with 2 decimal precision."""
    assert telemetry.bytes_to_mb(0) == 0.0
    assert telemetry.bytes_to_mb(1048576) == 1.0
    assert telemetry.bytes_to_mb(1048576 * 5) == 5.0
    # 1.5 MB = 1572864 bytes
    assert telemetry.bytes_to_mb(1572864) == 1.5


def test_cpu_usage_structure_and_types():
    """Verify get_cpu_usage returns expected structure and valid data types."""
    cpu = telemetry.get_cpu_usage(interval=None)
    assert isinstance(cpu, dict)
    
    expected_keys = {
        "overall_percent",
        "per_core_percent",
        "core_count_logical",
        "core_count_physical",
    }
    assert expected_keys.issubset(cpu.keys())
    
    assert isinstance(cpu["overall_percent"], (int, float))
    assert 0.0 <= cpu["overall_percent"] <= 100.0
    
    assert isinstance(cpu["per_core_percent"], list)
    assert len(cpu["per_core_percent"]) == cpu["core_count_logical"]
    assert cpu["core_count_logical"] >= 1
    if cpu["core_count_physical"] is not None:
        assert cpu["core_count_logical"] >= cpu["core_count_physical"]


def test_memory_usage_structure_and_values():
    """Verify get_memory_usage metrics and relationships."""
    mem = telemetry.get_memory_usage()
    assert isinstance(mem, dict)
    
    expected_keys = {
        "total_bytes",
        "available_bytes",
        "used_bytes",
        "percent",
        "total_mb",
        "available_mb",
        "used_mb",
    }
    assert expected_keys.issubset(mem.keys())
    
    assert mem["total_bytes"] > 0
    assert mem["available_bytes"] > 0
    assert mem["used_bytes"] > 0
    assert 0.0 <= mem["percent"] <= 100.0
    assert mem["available_bytes"] <= mem["total_bytes"]
    assert mem["total_mb"] > 0


def test_swap_usage_structure():
    """Verify get_swap_usage metrics."""
    swap = telemetry.get_swap_usage()
    assert isinstance(swap, dict)
    
    expected_keys = {
        "total_bytes",
        "used_bytes",
        "free_bytes",
        "percent",
        "total_mb",
        "used_mb",
        "free_mb",
    }
    assert expected_keys.issubset(swap.keys())
    assert swap["total_bytes"] >= 0
    assert 0.0 <= swap["percent"] <= 100.0


def test_system_resources_snapshot():
    """Verify get_system_resources aggregates all subsystems with valid UTC timestamp."""
    snapshot = telemetry.get_system_resources()
    assert isinstance(snapshot, dict)
    
    assert "time" in snapshot
    # Validate ISO timestamp
    parsed_time = datetime.fromisoformat(snapshot["time"])
    assert parsed_time is not None
    
    assert "cpu" in snapshot
    assert "memory" in snapshot
    assert "swap" in snapshot
    assert "disk" in snapshot
    
    disk = snapshot["disk"]
    assert disk["mount"] == "/"
    assert disk["total_mb"] > 0
    assert 0.0 <= disk["percent"] <= 100.0
