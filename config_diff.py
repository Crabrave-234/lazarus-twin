import difflib
from pathlib import Path


def compare_config_strings(
    content_old: str,
    content_new: str,
    name_a: str = "before",
    name_b: str = "after",
) -> str:
    lines_old = content_old.splitlines(keepends=True)
    lines_new = content_new.splitlines(keepends=True)

    diff = difflib.unified_diff(
        lines_old,
        lines_new,
        fromfile=name_a,
        tofile=name_b,
    )
    return "".join(diff)

def parse_diff_summary(content_old: str, content_new: str) -> dict:
    lines_old = content_old.splitlines()
    lines_new = content_new.splitlines()

    delta = list(difflib.ndiff(lines_old, lines_new))
    added = [line[2:] for line in delta if line.startswith("+ ")]
    removed = [line[2:] for line in delta if line.startswith("- ")]

    unified = compare_config_strings(content_old, content_new)

    return {
        "has_changes": bool(added or removed),
        "added_lines": added,
        "removed_lines": removed,
        "raw_diff": unified,
    }

def compare_config_files(path_a: str, path_b: str) -> dict:
    p1 = Path(path_a)
    p2 = Path(path_b)

    if not p1.is_file() or not p2.is_file():
        raise FileNotFoundError(f"One or both files do not exist: {path_a}, {path_b}")

    content_a = p1.read_text(encoding="utf-8")
    content_b = p2.read_text(encoding="utf-8")

    return parse_diff_summary(content_a, content_b)
