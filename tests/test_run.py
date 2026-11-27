import time
from pathlib import Path

import pytest

from tools.pipeline import GAME
from tools.run import RUN_DIR, frames_in, run_game, stop_reason


def snapshot(folder: Path) -> dict[str, tuple[int, int]]:
    root = folder.resolve()
    return {
        str(path.relative_to(root)): (path.stat().st_size, path.stat().st_mtime_ns)
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


@pytest.mark.game
def test_run_returns_within_the_time_limit(headless):
    started = time.monotonic()
    result = run_game(5)
    assert time.monotonic() - started < 12
    assert "memory: guest space at" in result.log


@pytest.mark.game
def test_run_writes_only_to_the_run_folder(headless):
    before = snapshot(GAME / "assets")
    run_game(5)
    assert snapshot(GAME / "assets") == before
    assert (RUN_DIR / "logs").is_dir()


def test_frames_are_read_from_the_last_renderer_line():
    log = "[    1.000] renderer: frame 60, 10 draws, 0 empty frames\n[    2.000] renderer: frame 120, 30 draws, 0 empty frames\n"
    assert frames_in(log) == 120
    assert frames_in("[    0.010] memory: guest space at 0x7000000000\n") == 0


def test_stop_reason_is_the_first_error_line():
    log = "[    0.019] d3d: CreateDevice 640x480\n[    0.320] error: indirect call to 00184A70 has no recompiled function\n[    0.320] error: guest trap at 001330F5\n"
    assert stop_reason(log) == "indirect call to 00184A70 has no recompiled function"
    assert stop_reason("[    0.019] d3d: CreateDevice 640x480\n") is None
