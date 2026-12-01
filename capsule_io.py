from datetime import datetime, timezone
import json
import os
from pathlib import Path
import tempfile
from typing import Any, Dict

def create_capsule(incident_id: str, service_name: str, exit_code: int, metrics: Dict[str, Any]) -> Dict[str, Any]:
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
    payload = json.dumps(capsule, indent=2, sort_keys=True)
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
