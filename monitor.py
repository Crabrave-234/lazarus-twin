#!/usr/bin/env python3

from datetime import datetime, timezone
import sys
import time
from typing import Any, Dict, Optional, Tuple
from telemetry import get_system_resources

def usage_capture() -> Tuple[bool, Dict[str, Any]]:
    try:
        data = get_system_resources()
        return True, data
    except Exception as exc:
        return False, {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "error_type": type(exc).__name__,
            "message": str(exc),
        }

def format_usage(snapshot: Dict[str, Any], iteration: int) -> str:
    cpu = snapshot["cpu"]["overall_percent"]
    ram_pct = snapshot["memory"]["percent"]
    ram_used = snapshot["memory"]["used_mb"]
    ram_total = snapshot["memory"]["total_mb"]
    disk_pct = snapshot["disk"]["percent"]
    return (
        f"[{iteration:04d}] CPU: {cpu:5.1f}% | "
        f"RAM: {ram_pct:5.1f}% ({ram_used:.0f}/{ram_total:.0f} MB) | "
        f"Disk: {disk_pct:5.1f}%"
    )

def run_monitor(interval: float = 1.0, max_iterations: Optional[int] = None, verbose:bool=False) -> Dict[str, int]:
    iteration = 0
    errors = 0
    consecutive_errors = 0
    print(f"==> Monitoring daemon active (interval={interval}s).\n")
    try:
        while max_iterations is None or iteration < max_iterations:
            iteration += 1
            success, result = usage_capture()

            if success:
                consecutive_errors = 0
                if verbose:
                    print(format_usage(result, iteration))
            else:
                errors += 1
                consecutive_errors += 1
                if verbose:
                    print(
                f"[{iteration:04d}] [ERROR] {result['error_type']}: {result['message']} "
                f"(consecutive={consecutive_errors})"
                    )

            time.sleep(interval)

    except KeyboardInterrupt:
        print("\n==> Interrupt received. Stopping daemon...")

    finally:
        print("==> Daemon has been Stopped")

    return {
        "iterations": iteration,
        "successes": iteration - errors,
        "errors": errors,
    }

if __name__ == "__main__":
    daemon_results = run_monitor(interval=1,verbose=True)
    print("\n" + "=" * 45)
    print("--- Daemon Summary ---")
    print(f"Total Iterations : {daemon_results['iterations']}")
    print(f"Successful Ticks : {daemon_results['successes']}")
    print(f"Failed Ticks     : {daemon_results['errors']}")
    print("=" * 45)

