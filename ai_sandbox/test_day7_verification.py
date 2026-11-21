"""
Automated Verification Suite for Day 7: hashlib SHA-256 State Fingerprinting
Tests hash_bytes, hash_file, check_file_integrity, and hash_directory in hasher.py.
"""

import hashlib
import sys
import tempfile
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

try:
    import hasher
except ImportError:
    print("FAIL: Could not import 'hasher.py'. Make sure you have created hasher.py in the project root.")
    sys.exit(1)


def test_hash_bytes():
    # Test string input
    sample_text = "lazarus-twin-test-payload"
    expected = hashlib.sha256(sample_text.encode("utf-8")).hexdigest()
    result = hasher.hash_bytes(sample_text)
    assert result == expected, f"Expected {expected}, got {result}"

    # Test raw bytes input
    raw_bytes = b"\x00\x01\x02\x03\xff"
    expected_bytes = hashlib.sha256(raw_bytes).hexdigest()
    result_bytes = hasher.hash_bytes(raw_bytes)
    assert result_bytes == expected_bytes, f"Expected {expected_bytes}, got {result_bytes}"

    # Test empty input
    empty_hash = hashlib.sha256(b"").hexdigest()
    assert hasher.hash_bytes("") == empty_hash
    assert hasher.hash_bytes(b"") == empty_hash

    print("PASS: hash_bytes (string, bytes, empty input)")


def test_hash_file_content_and_chunking():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        test_file = tmp_path / "service.conf"

        content = "port = 8080\nmax_connections = 500\nenv = production\n"
        test_file.write_text(content, encoding="utf-8")

        expected_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()
        computed_hash = hasher.hash_file(test_file)

        assert computed_hash == expected_hash, f"Expected {expected_hash}, got {computed_hash}"

        # Test chunking with small chunk size (forces multiple loop iterations)
        chunked_hash = hasher.hash_file(test_file, chunk_size=8)
        assert chunked_hash == expected_hash, "Chunking produced mismatched hash"

        # Test non-existent file raises FileNotFoundError
        missing_file = tmp_path / "does_not_exist.conf"
        try:
            hasher.hash_file(missing_file)
            assert False, "Expected FileNotFoundError for non-existent file"
        except FileNotFoundError:
            pass

    print("PASS: hash_file (exact content, chunking, and FileNotFoundError handling)")


def test_check_file_integrity():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        test_file = tmp_path / "nginx.conf"
        test_file.write_text("worker_processes 4;", encoding="utf-8")

        actual_hash = hashlib.sha256(b"worker_processes 4;").hexdigest()

        # Matching hash
        is_match, current_hash = hasher.check_file_integrity(test_file, actual_hash)
        assert is_match is True
        assert current_hash == actual_hash

        # Case insensitivity test for expected hash
        is_match_upper, _ = hasher.check_file_integrity(test_file, actual_hash.upper())
        assert is_match_upper is True, "check_file_integrity should handle uppercase expected hash"

        # Tampered / mismatched hash
        tampered_hash = "0" * 64
        is_match_tampered, current_hash = hasher.check_file_integrity(test_file, tampered_hash)
        assert is_match_tampered is False
        assert current_hash == actual_hash

    print("PASS: check_file_integrity (match, case-insensitivity, tamper detection)")


def test_hash_directory():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)

        (tmp_path / "app.conf").write_text("debug = false\n", encoding="utf-8")
        (tmp_path / "db.conf").write_text("pool_size = 20\n", encoding="utf-8")
        (tmp_path / "readme.txt").write_text("ignore me\n", encoding="utf-8")

        # Hash only .conf files
        hashes = hasher.hash_directory(tmp_path, pattern="*.conf")
        assert len(hashes) == 2
        assert "app.conf" in hashes
        assert "db.conf" in hashes
        assert "readme.txt" not in hashes

        # Verify values match individual hashes
        assert hashes["app.conf"] == hasher.hash_file(tmp_path / "app.conf")
        assert hashes["db.conf"] == hasher.hash_file(tmp_path / "db.conf")

    print("PASS: hash_directory (filtering pattern and snapshot mapping)")


def main():
    print("=" * 60)
    print("Running Day 7 hashlib State Fingerprinting Verification...")
    print("=" * 60)

    test_hash_bytes()
    test_hash_file_content_and_chunking()
    test_check_file_integrity()
    test_hash_directory()

    print("=" * 60)
    print("ALL DAY 7 VERIFICATION TESTS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    main()
