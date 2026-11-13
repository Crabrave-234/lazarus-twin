"""
Automated Verification Suite for Day 5: monitor.py
Lazarus-Twin Digital Twin Engine
"""

from unittest.mock import patch
import pytest

import monitor


def test_monitor_module_attributes():
    """Verify monitor.py exposes the core functions."""
    has_capture = hasattr(monitor, "usage_capture") or hasattr(monitor, "sample_telemetry")
    assert has_capture, "monitor.py should define a safe capture/sample function"
    
    has_formatter = hasattr(monitor, "format_usage") or hasattr(monitor, "format_status_line")
    assert has_formatter, "monitor.py should define format_usage or format_status_line"
    assert hasattr(monitor, "run_monitor"), "monitor.py should define run_monitor"


def test_usage_capture_success():
    """Verify usage_capture returns (True, dict) when telemetry succeeds."""
    capture_fn = getattr(monitor, "usage_capture", None) or getattr(monitor, "sample_telemetry")
    success, data = capture_fn()
    assert success is True
    assert isinstance(data, dict)
    assert "cpu" in data
    assert "memory" in data
    assert "disk" in data


def test_usage_capture_handles_exceptions():
    """Verify usage_capture catches exceptions and returns (False, error_info) without crashing."""
    capture_fn = getattr(monitor, "usage_capture", None) or getattr(monitor, "sample_telemetry")
    
    with patch("monitor.get_system_resources", side_effect=RuntimeError("Simulated Sensor Fault")):
        success, err = capture_fn()
        assert success is False
        assert isinstance(err, dict)
        assert err.get("error_type") == "RuntimeError"
        assert "Simulated Sensor Fault" in err.get("message", "")


def test_format_usage_line():
    """Verify format function generates a valid status string."""
    format_fn = getattr(monitor, "format_usage", None) or getattr(monitor, "format_status_line")
    fake_snapshot = {
        "cpu": {"overall_percent": 12.5},
        "memory": {"percent": 45.2, "used_mb": 4096.0, "total_mb": 16384.0},
        "disk": {"percent": 60.1},
    }
    line = format_fn(fake_snapshot, 1)
    assert isinstance(line, str)
    assert "0001" in line
    assert "12.5%" in line
    assert "45.2%" in line
    assert "60.1%" in line


def test_run_monitor_bounded_iterations():
    """Verify run_monitor respects max_iterations and runs fast with small interval."""
    summary = monitor.run_monitor(interval=0.01, max_iterations=3, verbose=False)
    assert isinstance(summary, dict)
    assert summary["iterations"] == 3
    assert summary["successes"] == 3
    assert summary["errors"] == 0


def test_run_monitor_resilience_to_failures():
    """Verify run_monitor logs failures without crashing when sampler fails."""
    capture_fn_name = "usage_capture" if hasattr(monitor, "usage_capture") else "sample_telemetry"
    
    mock_responses = [
        (False, {"error_type": "OSError", "message": "I/O Bus Busy"}),
        (True, {
            "cpu": {"overall_percent": 5.0},
            "memory": {"percent": 50.0, "used_mb": 1000.0, "total_mb": 2000.0},
            "disk": {"percent": 40.0},
        }),
        (False, {"error_type": "TimeoutError", "message": "Hardware Timeout"}),
    ]
    
    with patch(f"monitor.{capture_fn_name}", side_effect=mock_responses):
        summary = monitor.run_monitor(interval=0.01, max_iterations=3, verbose=False)
        assert summary["iterations"] == 3
        assert summary["successes"] == 1
        assert summary["errors"] == 2


def test_run_monitor_keyboard_interrupt_graceful_exit():
    """Verify run_monitor exits cleanly when KeyboardInterrupt is raised."""
    with patch("time.sleep", side_effect=KeyboardInterrupt):
        summary = monitor.run_monitor(interval=0.01, max_iterations=5, verbose=False)
        assert isinstance(summary, dict)
        assert summary["iterations"] >= 1
