from datetime import datetime, timezone
import json
from typing import Any, Dict, List, Optional
import psutil

def bytes_to_mb(byte_val: int) -> float:
    # convert bytes to mebibytes (1024^2) with 2 decimal precision
    return round(byte_val / 1048576.0, 2)

def get_cpu_usage() -> Dict[str, Any]:
    # non-blocking when interval is None
    num_logical = psutil.cpu_count(logical=True) or 1
    num_physical = psutil.cpu_count(logical=False)

    return {
        "overall_percent": psutil.cpu_percent(),
        "per_core_percent": psutil.cpu_percent(percpu=True),
        "core_count_logical": num_logical,
        "core_count_physical": num_physical,
    }


def get_memory_usage() -> Dict[str, Any]:
    # virtual memory statistics
    mem = psutil.virtual_memory()
    return {
        "total_bytes": mem.total,
        "available_bytes": mem.available,
        "used_bytes": mem.used,
        "percent": mem.percent,
        "total_mb": bytes_to_mb(mem.total),
        "available_mb": bytes_to_mb(mem.available),
        "used_mb": bytes_to_mb(mem.used),
    }

def get_swap_usage() -> Dict[str, Any]:
    # swap partition usage
    sw = psutil.swap_memory()
    return {
        "total_bytes": sw.total,
        "used_bytes": sw.used,
        "free_bytes": sw.free,
        "percent": sw.percent,
        "total_mb": bytes_to_mb(sw.total),
        "used_mb": bytes_to_mb(sw.used),
        "free_mb": bytes_to_mb(sw.free),
    }

def get_system_resources() -> Dict[str, Any]:
    # consolidate all host subsystems into a single snapshot
    disk = psutil.disk_usage("/")
    return {
        "time": datetime.now(timezone.utc).isoformat(),
        "cpu": get_cpu_usage(),
        "memory": get_memory_usage(),
        "swap": get_swap_usage(),
        "disk": {
            "mount": "/",
            "total_mb": bytes_to_mb(disk.total),
            "used_mb": bytes_to_mb(disk.used),
            "free_mb": bytes_to_mb(disk.free),
            "percent": disk.percent,
        },
    }

if __name__ == "__main__":
    snapshot = get_system_resources()
    print(json.dumps(snapshot, indent=2))
