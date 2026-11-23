"""
Lazarus-Twin: HTTP & JSON Payload Protocol Utilities (Day 10).
Defines standard payload envelopes, request/response headers,
checksum signing, and HTTP status code mappings.
"""

from datetime import datetime, timezone
import hashlib
import json
import platform
import time
from typing import Any, Dict, Optional, Union


DEFAULT_USER_AGENT = "Lazarus-Twin/0.1.0 (Arch Linux; x86_64)"

STATUS_CODE_DESCRIPTIONS: Dict[int, str] = {
    200: "OK - The telemetry payload was received and processed successfully.",
    201: "Created - Incident or metric resource successfully stored.",
    202: "Accepted - Payload queued for background twin replay processing.",
    400: "Bad Request - Malformed JSON or invalid schema format.",
    401: "Unauthorized - Missing or invalid agent authentication token.",
    403: "Forbidden - Operation not permitted by agent allowlist security rules.",
    404: "Not Found - Requested capsule or endpoint does not exist.",
    422: "Unprocessable Entity - Payload failed strict Pydantic validation.",
    500: "Internal Server Error - Unexpected failure inside Lazarus daemon.",
    503: "Service Unavailable - Sandbox or digital twin cloner is busy.",
}


def explain_status_code(status_code: int) -> Dict[str, Any]:
    """Provide structured diagnostic info for an HTTP status code."""
    description = STATUS_CODE_DESCRIPTIONS.get(
        status_code, f"HTTP Status {status_code} - Unmapped or custom status."
    )
    is_success = 200 <= status_code < 300
    is_client_error = 400 <= status_code < 500
    is_server_error = 500 <= status_code < 600

    return {
        "status_code": status_code,
        "description": description,
        "is_success": is_success,
        "is_client_error": is_client_error,
        "is_server_error": is_server_error,
    }


def compute_payload_signature(payload: Union[Dict[str, Any], bytes, str]) -> str:
    """
    Compute a deterministic SHA-256 digest of a JSON payload for tamper-proofing.
    Uses sorted keys and separators without whitespace.
    """
    if isinstance(payload, dict):
        raw_bytes = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    elif isinstance(payload, str):
        raw_bytes = payload.encode("utf-8")
    else:
        raw_bytes = payload

    return hashlib.sha256(raw_bytes).hexdigest()


def get_standard_headers(
    auth_token: Optional[str] = None,
    signature: Optional[str] = None,
    custom_headers: Optional[Dict[str, str]] = None,
) -> Dict[str, str]:
    """
    Build standard Lazarus-Twin HTTP headers for client requests and server responses.
    """
    headers = {
        "User-Agent": DEFAULT_USER_AGENT,
        "Content-Type": "application/json",
        "Accept": "application/json",
        "X-Lazarus-Agent": "Lazarus-Twin-Daemon",
        "X-Lazarus-Node": platform.node() or "arch-unknown",
    }
    if auth_token:
        headers["Authorization"] = f"Bearer {auth_token}"
    if signature:
        headers["X-Lazarus-Signature"] = signature
    if custom_headers:
        headers.update(custom_headers)
    return headers


def build_telemetry_payload(
    cpu_stats: Dict[str, Any],
    memory_stats: Dict[str, Any],
    swap_stats: Optional[Dict[str, Any]] = None,
    extra_metadata: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Wrap raw hardware readings into a standardized Lazarus-Twin telemetry payload envelope.
    """
    now = time.time()
    payload = {
        "schema_version": "1.0.0",
        "timestamp": now,
        "iso_timestamp": datetime.now(timezone.utc).isoformat(),
        "host": {
            "hostname": platform.node(),
            "os": platform.system(),
            "kernel": platform.release(),
        },
        "metrics": {
            "cpu": cpu_stats,
            "memory": memory_stats,
            "swap": swap_stats or {},
        },
        "metadata": extra_metadata or {},
    }
    # Embed signature inside envelope for payload integrity verification
    payload["checksum"] = compute_payload_signature(payload["metrics"])
    return payload


def build_incident_payload(
    event_type: str,
    severity: str,
    description: str,
    context: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Wrap an alert/incident into a standard JSON envelope.
    """
    payload = {
        "schema_version": "1.0.0",
        "timestamp": time.time(),
        "iso_timestamp": datetime.now(timezone.utc).isoformat(),
        "event_type": event_type,
        "severity": severity.upper(),
        "description": description,
        "context": context or {},
    }
    payload["checksum"] = compute_payload_signature(payload)
    return payload


if __name__ == "__main__":
    print("[*] Generating standard Lazarus telemetry payload envelope...")
    sample_payload = build_telemetry_payload(
        cpu_stats={"overall_percent": 14.2, "core_count": 8},
        memory_stats={"percent": 65.4, "used_mb": 4200.0, "total_mb": 16000.0},
    )
    headers = get_standard_headers(signature=sample_payload["checksum"])
    print("[+] Payload Generated:\n", json.dumps(sample_payload, indent=2))
    print("[+] Request Headers:\n", json.dumps(headers, indent=2))
    print("[+] Status 422 Info:", explain_status_code(422))
