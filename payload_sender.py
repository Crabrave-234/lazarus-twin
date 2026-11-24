"""
Lazarus-Twin: Telemetry & Incident Payload Transmitter (Day 11).
Uses `requests` to transmit system health snapshots and crash payloads
to local or remote ingest endpoints with timeout and error resilience.
"""

from pathlib import Path
import sys
import time
from typing import Any, Dict, Optional, Union
import requests

from http_payloads import (
    build_incident_payload,
    build_telemetry_payload,
    compute_payload_signature,
    get_standard_headers,
)
import telemetry


def send_payload(
    url: str,
    payload: Dict[str, Any],
    timeout: float = 5.0,
    auth_token: Optional[str] = None,
    custom_headers: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """
    Transmit an arbitrary JSON payload via HTTP POST.
    Includes deterministic checksum header and robust exception handling.
    """
    sig = compute_payload_signature(payload)
    headers = get_standard_headers(auth_token=auth_token, signature=sig, custom_headers=custom_headers)

    try:
        response = requests.post(
            url,
            json=payload,
            headers=headers,
            timeout=timeout,
        )
        # Attempt to parse response body as JSON
        try:
            resp_body = response.json()
        except Exception:
            resp_body = {"raw_text": response.text}

        return {
            "success": response.ok,
            "status_code": response.status_code,
            "response": resp_body,
            "error": None,
        }

    except requests.exceptions.Timeout:
        return {
            "success": False,
            "status_code": 408,
            "response": None,
            "error": f"Request to {url} timed out after {timeout} seconds.",
        }
    except requests.exceptions.ConnectionError as err:
        return {
            "success": False,
            "status_code": 503,
            "response": None,
            "error": f"Connection refused or network unreachable: {err}",
        }
    except requests.exceptions.RequestException as err:
        return {
            "success": False,
            "status_code": 500,
            "response": None,
            "error": f"HTTP transport error: {err}",
        }


def send_telemetry_snapshot(
    url: str,
    timeout: float = 5.0,
    auth_token: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Collect live hardware telemetry from Arch Linux (via telemetry.py)
    and POST it to the target ingest URL.
    """
    cpu_info = telemetry.get_cpu_usage()
    mem_info = telemetry.get_memory_usage()
    swap_info = telemetry.get_swap_usage()

    payload = build_telemetry_payload(
        cpu_stats=cpu_info,
        memory_stats=mem_info,
        swap_stats=swap_info,
    )
    return send_payload(url, payload, timeout=timeout, auth_token=auth_token)


def send_incident_alert(
    url: str,
    event_type: str,
    severity: str,
    description: str,
    context: Optional[Dict[str, Any]] = None,
    timeout: float = 5.0,
    auth_token: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Construct and send an urgent incident/anomaly payload.
    """
    payload = build_incident_payload(
        event_type=event_type,
        severity=severity,
        description=description,
        context=context,
    )
    return send_payload(url, payload, timeout=timeout, auth_token=auth_token)


if __name__ == "__main__":
    # Test dispatch against httpbin or local endpoint
    test_target = "https://httpbin.org/post"
    print(f"[*] Dispatching live Arch Linux telemetry snapshot to {test_target}...")
    result = send_telemetry_snapshot(test_target, timeout=8.0)
    if result["success"]:
        print(f"[+] Successfully sent! Status code: {result['status_code']}")
        print(f"[+] Server echoed payload checksum: {result['response'].get('headers', {}).get('X-Lazarus-Signature')}")
    else:
        print(f"[-] Transmission failed ({result['status_code']}): {result['error']}")
