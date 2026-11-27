import os
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
BINARY = ROOT / "build" / "mac" / "tmnt_recomp"
RUN = ROOT / "tools" / "mac" / "run.sh"


def run_game(seconds, mode=None):
    if not BINARY.is_file() or not (ROOT / "game" / "default.xbe").is_file():
        pytest.skip("macOS build or game files are not available")
    env = dict(os.environ)
    env.pop("TMNT_TEST_SIGNAL", None)
    if mode:
        env["TMNT_TEST_SIGNAL"] = mode
    result = subprocess.run(["bash", str(RUN), str(seconds)], cwd=ROOT, env=env, capture_output=True, text=True)
    log = Path(re.search(r"log: (\S+) \(exit", result.stdout).group(1))
    text = log.read_text()
    log.unlink()
    return result.returncode, text


def test_crash_in_game_thread_is_reported():
    code, log = run_game(20, "1")
    assert code == 139
    assert "[TMNT] fatal signal 11" in log


def test_stack_overflow_in_game_thread_is_reported():
    code, log = run_game(20, "overflow")
    assert code in (128 + 10, 128 + 11)
    assert f"[TMNT] fatal signal {code - 128}" in log
    assert "guest esp" in log


def test_run_leaves_no_files_in_repository_root():
    (ROOT / "xbox_kernel.log").unlink(missing_ok=True)
    code, log = run_game(3)
    assert code == 124
    assert "[TMNT] Entering guest" in log
    assert not (ROOT / "xbox_kernel.log").exists()
