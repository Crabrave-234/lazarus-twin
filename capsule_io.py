import json
from datetime import datetime,timezone
from pathlib import Path
from typing import Any, Dict

def create_capsule(incident_id:str, service_name:str, exit_code:int, metrics:Dict[str, Any]) -> Dict[str, Any]:
    return {
        "version": "1.0",
        "incident_id": incident_id,
        "service_name": service_name,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "status": "GOOD" if exit_code == 0 else "CRASHED",
        "code": exit_code,
        "metrics": metrics,
    }

def save_capsule(capsule:Dict[str, Any], filepath:str|Path) -> Path:
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(capsule, f, indent=2, sort_keys=True)
    return path

def load_capsule(filepath:str|Path) -> Dict[str,Any]:
    path = Path(filepath)
    if not path.is_file():
        raise FileNotFoundError(f"Capsule not found at {path}")
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data

def main():
    print("Creating test incident capsule...")
    sample_metrics = {
        "cpu_percent": 94.2,
        "ram_mb": 2048.0,
        "open_fds": 512,
    }

    capsule = create_capsule(
        incident_id="INC_2027_690",
        service_name="ngnix-gateway",
        exit_code=137,
        metrics=sample_metrics
    )

    target_file = Path("capsules/test_capsule.json")
    saved_path = save_capsule(capsule, target_file)
    print(f"The capsule has been saved to: {target_file}")

    loaded_capsule = load_capsule(target_file)
    print(f"Loaded incident: {loaded_capsule['incident_id']}")
    print(f"Service Name: {loaded_capsule['service_name']}")
    print(f"server Status: {loaded_capsule['status']} (Exit code: {loaded_capsule['code']})")
    print(f"Resource Metrics: {loaded_capsule['metrics']}")

if __name__ == "__main__":
    main()




