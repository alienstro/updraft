import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

FILES = [
    "Makefile",
    "scripts/install.sh",
    ".github/workflows/ci.yml",
    "CONTRIBUTING.md",
    "SECURITY.md",
    ".env.example",
    "LICENSE",
]
TARGETS = ["help", "app", "app-debug", "demo", "doctor", "test", "clean"]
KEY_PATTERNS = [
    re.compile(r"(^|[^A-Za-z0-9])sk-ant-[A-Za-z0-9_-]{20,}"),
    re.compile(r"(^|[^A-Za-z0-9])sk-[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
]
SKIP_DIRS = {".venv", ".git", ".ship-fast", "runs", "__pycache__", ".pytest_cache"}


def test_files_exist():
    for name in FILES:
        if name == ".env.example":
            _read_env_example()  # skips when reads of .env.* are denied
        assert (ROOT / name).is_file(), name


def test_make_help_lists_targets():
    out = subprocess.run(
        ["make", "-s", "help"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout
    for t in TARGETS:
        assert re.search(r"^\s*" + re.escape(t) + r"\s", out, re.M), t


def _read_env_example():
    try:
        return (ROOT / ".env.example").read_text()
    except PermissionError:
        pytest.skip("reads of .env.* are denied here")


def test_env_example_values_empty():
    for line in _read_env_example().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        key, _, value = line.partition("=")
        assert key and value == "", line


def test_ci_pins_uses_to_sha():
    text = (ROOT / ".github/workflows/ci.yml").read_text()
    uses = re.findall(r"uses:\s*(\S+)", text)
    assert uses
    for u in uses:
        assert re.fullmatch(r"[\w.-]+/[\w./-]+@[0-9a-f]{40}", u), u


def test_install_script_syntax():
    subprocess.run(["bash", "-n", str(ROOT / "scripts/install.sh")], check=True)


def test_no_key_patterns():
    for path in ROOT.rglob("*"):
        if not path.is_file() or SKIP_DIRS & set(path.relative_to(ROOT).parts):
            continue
        if path.name == "test_release_files.py":
            continue
        try:
            text = path.read_text()
        except (UnicodeDecodeError, OSError):
            continue
        for pat in KEY_PATTERNS:
            assert not pat.search(text), f"{path}: {pat.pattern}"
