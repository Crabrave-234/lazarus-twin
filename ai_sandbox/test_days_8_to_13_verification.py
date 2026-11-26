"""
Verification Suite for Lazarus-Twin Days 8 through 13.
Tests SQLite DDL, parameterized queries, HTTP envelopes, payload transmission,
FastAPI endpoints, and Pydantic schema validation.
"""

import os
from pathlib import Path
import sqlite3
import tempfile
import time
from fastapi.testclient import TestClient
import pytest

# Project root imports
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import db
import http_payloads
import payload_sender
import schemas
from api import app


def test_day_8_sqlite_ddl():
    """Verify Day 8: SQLite connection, WAL mode, tables, and indices."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
        test_db_path = Path(tmp.name)

    try:
        # Initialize schema
        db.init_db(test_db_path)
        tables = db.get_table_names(test_db_path)
        assert "system_metrics" in tables, "system_metrics table missing"
        assert "config_events" in tables, "config_events table missing"
        assert "incidents" in tables, "incidents table missing"

        # Verify WAL mode and foreign keys
        with db.get_connection(test_db_path) as conn:
            wal_mode = conn.execute("PRAGMA journal_mode;").fetchone()[0]
            assert wal_mode.lower() == "wal", f"Expected WAL mode, got {wal_mode}"
            fk = conn.execute("PRAGMA foreign_keys;").fetchone()[0]
            assert fk == 1, "Foreign keys not enabled"

        # Idempotency check: run init_db again without error
        db.init_db(test_db_path)

        print("[PASS] Day 8: SQLite connection, schema DDL, WAL mode, and idempotency verified.")
    finally:
        if test_db_path.exists():
            test_db_path.unlink()
        for suffix in ["-wal", "-shm"]:
            p = Path(str(test_db_path) + suffix)
            if p.exists():
                p.unlink()


def test_day_9_parameterized_queries():
    """Verify Day 9: Parameterized queries, inserts, and SQL injection safety."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
        test_db_path = Path(tmp.name)

    try:
        db.init_db(test_db_path)

        # 1. Insert metrics
        m1 = db.record_metric(15.0, 45.0, 3600.0, 5.0, db_path=test_db_path)
        m2 = db.record_metric(95.0, 88.5, 7100.0, 12.0, db_path=test_db_path)
        assert m1 > 0 and m2 > m1

        recent = db.get_recent_metrics(limit=5, db_path=test_db_path)
        assert len(recent) == 2
        assert recent[0]["id"] == m2

        # 2. Query RAM spikes
        spikes = db.get_ram_spikes(threshold_percent=80.0, limit=5, db_path=test_db_path)
        assert len(spikes) == 1
        assert spikes[0]["ram_percent"] == 88.5

        # 3. Test SQL Injection resistance in config_event and incident
        malicious_input = "'; DROP TABLE system_metrics; --"
        cid = db.record_config_event("/etc/nginx.conf", malicious_input, diff_summary=malicious_input, db_path=test_db_path)
        assert cid > 0

        # Verify table was NOT dropped
        tables = db.get_table_names(test_db_path)
        assert "system_metrics" in tables, "SQL Injection vulnerability: table was dropped!"

        inc_id = db.record_incident("RAM_SPIKE", "CRITICAL", f"Attack attempt: {malicious_input}", db_path=test_db_path)
        assert inc_id > 0
        incidents = db.get_recent_incidents(db_path=test_db_path)
        assert len(incidents) == 1
        assert malicious_input in incidents[0]["description"]

        print("[PASS] Day 9: Parameterized queries, RAM spike filters, and SQL injection defense verified.")
    finally:
        if test_db_path.exists():
            test_db_path.unlink()
        for suffix in ["-wal", "-shm"]:
            p = Path(str(test_db_path) + suffix)
            if p.exists():
                p.unlink()


def test_day_10_http_payloads():
    """Verify Day 10: Standard payload envelopes, checksums, headers, and status mapping."""
    payload = http_payloads.build_telemetry_payload(
        cpu_stats={"overall_percent": 25.0},
        memory_stats={"percent": 55.0, "used_mb": 4000.0},
    )
    assert payload["schema_version"] == "1.0.0"
    assert "checksum" in payload
    assert len(payload["checksum"]) == 64  # SHA-256

    sig = http_payloads.compute_payload_signature(payload["metrics"])
    assert sig == payload["checksum"]

    headers = http_payloads.get_standard_headers(signature=sig, auth_token="test-secret")
    assert headers["Authorization"] == "Bearer test-secret"
    assert headers["X-Lazarus-Signature"] == sig

    stat_422 = http_payloads.explain_status_code(422)
    assert stat_422["is_client_error"] is True
    assert "Pydantic" in stat_422["description"]

    print("[PASS] Day 10: Payload envelopes, checksum signing, and HTTP status diagnostics verified.")


def test_day_11_payload_sender():
    """Verify Day 11: HTTP request dispatching and graceful error handling."""
    # 1. Test against unreachable local port to ensure graceful error handling
    result = payload_sender.send_payload(
        url="http://127.0.0.1:59999/unreachable",
        payload={"ping": "test"},
        timeout=1.0,
    )
    assert result["success"] is False
    assert result["status_code"] in [503, 500]
    assert result["error"] is not None

    print("[PASS] Day 11: Payload transmitter and timeout/error resilience verified.")


def test_day_12_and_13_api_and_pydantic():
    """Verify Days 12 & 13: FastAPI endpoints and Pydantic validation."""
    with TestClient(app) as client:
        # 1. Health check
        resp = client.get("/")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"
        assert data["service"] == "lazarus-twin"

        # 2. Live telemetry
        resp = client.get("/telemetry/live")
        assert resp.status_code == 200
        data = resp.json()
        assert "cpu" in data and "memory" in data

        # 3. Ingest valid metric
        metric_payload = {
            "cpu_percent": 18.5,
            "ram_percent": 72.0,
            "ram_used_mb": 5800.0,
            "swap_percent": 4.1,
        }
        resp = client.post("/metrics", json=metric_payload)
        assert resp.status_code == 201
        assert resp.json()["status"] == "recorded"

        # 4. Ingest INVALID metric (Pydantic validation failure: CPU > 100%)
        bad_metric = {
            "cpu_percent": 150.0,  # Invalid! Max is 100.0
            "ram_percent": 50.0,
            "ram_used_mb": 1000.0,
            "swap_percent": 0.0,
        }
        resp = client.post("/metrics", json=bad_metric)
        assert resp.status_code == 422, "Pydantic did not reject invalid CPU > 100%"

        # 5. Ingest valid config event
        valid_hash = "a" * 64
        config_payload = {
            "filepath": "/etc/sysctl.d/99-lazarus.conf",
            "file_hash": valid_hash,
            "diff_summary": "+vm.max_map_count=262144",
        }
        resp = client.post("/config/events", json=config_payload)
        assert resp.status_code == 201

        # 6. Ingest INVALID config event (hash length is not 64)
        bad_config = {
            "filepath": "/etc/sysctl.d/99-lazarus.conf",
            "file_hash": "not_a_valid_sha256",
        }
        resp = client.post("/config/events", json=bad_config)
        assert resp.status_code == 422, "Pydantic did not reject invalid SHA-256 length"

        # 7. Ingest valid incident
        incident_payload = {
            "event_type": "RAM_SPIKE",
            "severity": "CRITICAL",
            "description": "Virtual memory usage reached 94.8% under stress load.",
        }
        resp = client.post("/incidents", json=incident_payload)
        assert resp.status_code == 201

        # 8. Ingest INVALID incident (invalid severity)
        bad_incident = {
            "event_type": "RAM_SPIKE",
            "severity": "NOT_A_VALID_SEVERITY",
            "description": "Foo",
        }
        resp = client.post("/incidents", json=bad_incident)
        assert resp.status_code == 422, "Pydantic did not reject invalid severity"

        # 9. Query endpoints
        assert client.get("/metrics/recent").status_code == 200
        assert client.get("/config/events").status_code == 200
        assert client.get("/incidents").status_code == 200

        print("[PASS] Days 12 & 13: FastAPI routes and Pydantic validation thoroughly verified.")


if __name__ == "__main__":
    test_day_8_sqlite_ddl()
    test_day_9_parameterized_queries()
    test_day_10_http_payloads()
    test_day_11_payload_sender()
    test_day_12_and_13_api_and_pydantic()
    print("\n[SUCCESS] ALL DAYS 8 TO 13 TESTS PASSED!")
