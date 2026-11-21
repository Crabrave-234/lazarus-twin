"""
Automated Verification Suite for Day 6: difflib Config Drift Detection
Tests compare_config_strings, parse_diff_summary, and compare_config_files.
"""

import sys
import tempfile
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import config_diff


def test_identical_strings():
    text = "[service]\nname = api\nworkers = 2\n"
    diff = config_diff.compare_config_strings(text, text)
    assert diff == "", f"Expected empty diff for identical strings, got:\n{diff}"

    summary = config_diff.parse_diff_summary(text, text)
    assert summary["has_changes"] is False, "Expected has_changes to be False"
    assert summary["added_lines"] == [], "Expected empty added_lines"
    assert summary["removed_lines"] == [], "Expected empty removed_lines"
    assert summary["raw_diff"] == "", "Expected empty raw_diff"
    print("PASS: Identical strings test")


def test_string_modifications():
    v1 = "port = 80\nworkers = 2\ntimeout = 30\n"
    v2 = "port = 8080\nworkers = 2\ntimeout = 30\ndebug = true\n"

    diff = config_diff.compare_config_strings(v1, v2, name_a="v1.conf", name_b="v2.conf")
    assert "--- v1.conf" in diff
    assert "+++ v2.conf" in diff
    assert "-port = 80" in diff
    assert "+port = 8080" in diff
    assert "+debug = true" in diff

    summary = config_diff.parse_diff_summary(v1, v2)
    assert summary["has_changes"] is True
    assert "port = 80" in summary["removed_lines"]
    assert "port = 8080" in summary["added_lines"]
    assert "debug = true" in summary["added_lines"]
    print("PASS: String modifications test")


def test_compare_config_files():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        f1 = tmp_path / "app_v1.conf"
        f2 = tmp_path / "app_v2.conf"

        f1.write_text("env = production\ncache = redis\n", encoding="utf-8")
        f2.write_text("env = staging\ncache = redis\n", encoding="utf-8")

        summary = config_diff.compare_config_files(str(f1), str(f2))
        assert summary["has_changes"] is True
        assert "env = production" in summary["removed_lines"]
        assert "env = staging" in summary["added_lines"]

        # Test non-existent file handling
        try:
            config_diff.compare_config_files(str(f1), str(tmp_path / "missing.conf"))
            assert False, "Expected FileNotFoundError for missing file"
        except FileNotFoundError:
            pass

    print("PASS: File comparison & error handling test")


if __name__ == "__main__":
    test_identical_strings()
    test_string_modifications()
    test_compare_config_files()
    print("\nALL DAY 6 TESTS PASSED SUCCESSFULLY!")
