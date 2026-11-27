import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_PREFIXES = ("game/", "generated/", "analysis/", "build/", "out/", "logs/")
FORBIDDEN_SUFFIXES = (".xbe", ".iso", ".dat", ".afs", ".sfd", ".adx", ".log")
SDK_TOOL_OUTPUT = re.compile(r"^sdk/tools/[^/]+/output/")
SYNTHETIC_FIXTURES = {"sdk/tools/conformance/test.xbe"}
SIZE_LIMIT = 5 * 1024 * 1024
MUST_BE_IGNORED = (
    "game",
    "generated/gen/recomp_0000.c",
    "analysis/xbe.json",
    "sdk/tools/disasm/output/functions.json",
    "sdk/tools/func_id/output/identified_functions.json",
    "sdk/tools/abi_analysis/output/abi_functions.json",
    "logs/lift.txt",
    "out/logs/mac.log",
    "build/mac/tmnt_recomp",
    "xbox_kernel.log",
)


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def test_no_game_or_generated_files_tracked():
    tracked = git("ls-files").stdout.splitlines()
    offenders = [
        path
        for path in tracked
        if path not in SYNTHETIC_FIXTURES
        and (
            path == "game"
            or path.startswith(FORBIDDEN_PREFIXES)
            or path.lower().endswith(FORBIDDEN_SUFFIXES)
            or SDK_TOOL_OUTPUT.match(path)
        )
    ]
    assert offenders == []


def test_no_large_files_tracked_outside_sdk():
    tracked = git("ls-files").stdout.splitlines()
    large = [
        path
        for path in tracked
        if not path.startswith("sdk/") and (ROOT / path).is_file() and (ROOT / path).stat().st_size > SIZE_LIMIT
    ]
    assert large == []


@pytest.mark.parametrize("path", MUST_BE_IGNORED)
def test_output_locations_are_ignored(path):
    assert git("check-ignore", "-q", "--no-index", path).returncode == 0
