from datetime import datetime, timezone
import json
import os
from pathlib import Path
import tempfile
from typing import Any, Dict

def create_capsule(incident_id: str, service_name: str, exit_code: int, metrics: Dict[str, Any]) -> Dict[str, Any]:
    # status is GOOD on clean exit (0), CRASHED on any error code
    return {
        "version": "1.0",
        "incident_id": incident_id,
        "service_name": service_name,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "status": "GOOD" if exit_code == 0 else "CRASHED",
        "code": exit_code,
        "metrics": metrics,
    }

def save_capsule(capsule: Dict[str, Any], filepath: str | Path) -> Path:
    target = Path(filepath).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    # serialize with deterministic key sorting for hashing/git diffs
    payload = json.dumps(capsule, indent=2, sort_keys=True)
    # write to sibling tmp file first, then atomic rename
    fd, tmp_file = tempfile.mkstemp(dir=target.parent, prefix=".capsule_")

    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp_file, target)
    except Exception:
        if os.path.exists(tmp_file):
            os.unlink(tmp_file)
        raise

    return target

def load_capsule(filepath: str | Path) -> Dict[str, Any]:
    src = Path(filepath).resolve()
    if not src.is_file():
        raise FileNotFoundError(f"Capsule not found at {src}")

    with open(src, "r", encoding="utf-8") as stream:
        return json.load(stream)

if __name__ == "__main__":
    demo = create_capsule(
        "INC-2027-01",
        "nginx-gateway",
        137,
        {"cpu_percent": 98.4, "ram_mb": 1024.0},
    )
    saved = save_capsule(demo, "capsules/sample.json")
    print(f"Saved: {saved}")
    loaded = load_capsule(saved)
    print(f"Loaded incident: {loaded['incident_id']} (status: {loaded['status']})")
