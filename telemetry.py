from datetime import datetime, timezone
import psutil

def bytes_to_mb(byte_val:int) -> float:
    return round(byte_val / 1048576, 2)


def get_cpu_usage(interval: float | None = None) -> dict:
    return {
        "overall_percent": psutil.cpu_percent(interval=interval),
        "per_core_percent": psutil.cpu_percent(interval=interval, percpu=True),
        "core_count_logical": psutil.cpu_count(logical=True),
        "core_count_physical": psutil.cpu_count(logical=False),
    }

def get_memory_usage() -> dict:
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

def get_swap_usage() -> dict:
    swap = psutil.swap_memory()
    return {
        "total_bytes": swap.total,
        "used_bytes": swap.used,
        "free_bytes": swap.free,
        "percent": swap.percent,
        "total_mb": bytes_to_mb(swap.total),
        "used_mb": bytes_to_mb(swap.used),
        "free_mb": bytes_to_mb(swap.free),
    }


def get_system_resources() -> dict:
    disk = psutil.disk_usage("/")
    return {
        "time": datetime.now(timezone.utc).isoformat(),
        "cpu": get_cpu_usage(interval=None),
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

def main():
    import json
    snapshot = get_system_resources()
    print(json.dumps(snapshot, indent=2))

if __name__ == "__main__":
    main()
