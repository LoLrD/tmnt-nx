import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_PREFIXES = ("game/", "generated/", "analysis/", "build/", "out/")
FORBIDDEN_SUFFIXES = (".xbe", ".iso", ".dat", ".afs", ".sfd", ".adx")
SYNTHETIC_FIXTURES = {"sdk/tools/conformance/test.xbe"}


def test_no_game_or_generated_files_tracked():
    tracked = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.splitlines()
    offenders = [
        path
        for path in tracked
        if path not in SYNTHETIC_FIXTURES
        and (
            path == "game"
            or path.startswith(FORBIDDEN_PREFIXES)
            or path.lower().endswith(FORBIDDEN_SUFFIXES)
        )
    ]
    assert offenders == []
