"""
AI Verification Harness for Day 2: Dictionaries & JSON Serialization.
Tests all capsule_io functions, edge cases, and deterministic output.
"""
import sys
import json
import tempfile
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from capsule_io import create_capsule, save_capsule, load_capsule

def test_create_capsule_structure():
    metrics = {"cpu": 10.0, "ram": 500}
    c_healthy = create_capsule("TEST-01", "worker", 0, metrics)
    assert c_healthy["status"] == "GOOD"
    assert c_healthy["code"] == 0
    assert "timestamp" in c_healthy
    assert c_healthy["metrics"] == metrics

    c_crash = create_capsule("TEST-02", "worker", 1, metrics)
    assert c_crash["status"] == "CRASHED"
    assert c_crash["code"] == 1
    print("[PASS] create_capsule structure and status logic verified.")

def test_save_and_load_roundtrip():
    with tempfile.TemporaryDirectory() as tmpdir:
        test_file = Path(tmpdir) / "sub" / "capsule.json"
        data = create_capsule("INC-100", "test-svc", 137, {"load": 4.2})
        
        saved_path = save_capsule(data, test_file)
        assert saved_path.exists()
        
        loaded = load_capsule(saved_path)
        assert loaded["incident_id"] == "INC-100"
        assert loaded["metrics"]["load"] == 4.2
        print("[PASS] save_capsule and load_capsule roundtrip verified.")

def test_deterministic_key_sorting():
    # Two dictionaries with identical keys inserted in different orders
    d1 = {"z_key": 1, "a_key": 2, "m_key": 3}
    d2 = {"a_key": 2, "m_key": 3, "z_key": 1}
    
    with tempfile.TemporaryDirectory() as tmpdir:
        p1 = Path(tmpdir) / "p1.json"
        p2 = Path(tmpdir) / "p2.json"
        
        save_capsule(d1, p1)
        save_capsule(d2, p2)
        
        raw1 = p1.read_text(encoding="utf-8")
        raw2 = p2.read_text(encoding="utf-8")
        
        assert raw1 == raw2, "Keys were not deterministically sorted!"
        print("[PASS] Deterministic key sorting verified.")

def test_error_handling():
    with tempfile.TemporaryDirectory() as tmpdir:
        non_existent = Path(tmpdir) / "missing.json"
        try:
            load_capsule(non_existent)
            assert False, "Should have raised FileNotFoundError"
        except FileNotFoundError:
            pass

        corrupt_file = Path(tmpdir) / "corrupt.json"
        corrupt_file.write_text("{ this is not valid json: 123 ", encoding="utf-8")
        try:
            load_capsule(corrupt_file)
            assert False, "Should have raised JSONDecodeError"
        except json.JSONDecodeError:
            pass
        print("[PASS] FileNotFoundError and JSONDecodeError handling verified.")

if __name__ == "__main__":
    test_create_capsule_structure()
    test_save_and_load_roundtrip()
    test_deterministic_key_sorting()
    test_error_handling()
    print("\n>>> ALL DAY 2 VERIFICATION CHECKS PASSED SUCCESSFULLY! <<<")
