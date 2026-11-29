import time

import pytest

from tools.pipeline import GAME
from tools.run import RUN_DIR, RunResult, changed, clean, frames_in, played_to, run_game, snapshot, stop_reason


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
    assert changed(before, snapshot(GAME / "assets")) == []
    assert (RUN_DIR / "logs").is_dir()


def test_frames_are_read_from_the_last_renderer_line():
    log = "[    1.000] renderer: frame 60, 10 draws, 0 empty frames\n[    2.000] renderer: frame 120, 30 draws, 0 empty frames\n"
    assert frames_in(log) == 120
    assert frames_in("[    0.010] memory: guest space at 0x7000000000\n") == 0


def test_stop_reason_is_the_first_error_line():
    log = "[    0.019] d3d: CreateDevice 640x480\n[    0.320] error: indirect call to 00184A70 has no recompiled function\n[    0.320] error: guest trap at 001330F5\n"
    assert stop_reason(-6, log) == "indirect call to 00184A70 has no recompiled function"


def test_a_running_game_has_no_stop_reason():
    assert stop_reason(None, "[    0.320] error: memory: commit 00400000+1000 failed\n") is None


def test_a_crash_without_an_error_line_names_the_exit_code():
    assert stop_reason(-11, "[    0.019] d3d: CreateDevice 640x480\n") == "exit code -11"


def test_changed_game_files_are_reported(tmp_path):
    (tmp_path / "a.dat").write_bytes(b"1")
    before = snapshot(tmp_path)
    (tmp_path / "saves").mkdir()
    assert changed(before, snapshot(tmp_path)) == ["saves"]


def test_clean_empties_the_folder(tmp_path):
    (tmp_path / "hdd").mkdir()
    (tmp_path / "hdd" / "save").write_text("x")
    (tmp_path / "run.out").write_text("x")
    clean(tmp_path, keep_hdd=False)
    assert list(tmp_path.iterdir()) == []


def test_clean_can_keep_the_hard_disk(tmp_path):
    (tmp_path / "hdd").mkdir()
    (tmp_path / "hdd" / "save").write_text("x")
    (tmp_path / "cap").mkdir()
    (tmp_path / "run.out").write_text("x")
    clean(tmp_path, keep_hdd=True)
    assert [path.name for path in tmp_path.iterdir()] == ["hdd"]
    assert (tmp_path / "hdd" / "save").read_text() == "x"


def test_clean_creates_a_missing_folder(tmp_path):
    clean(tmp_path / "run", keep_hdd=True)
    assert (tmp_path / "run").is_dir()


def test_played_to_returns_a_run_that_reached_the_frame():
    result = RunResult(None, 9000, "", None)
    assert played_to(result, 9000) is result


def test_played_to_names_the_frame_a_short_run_stopped_at():
    with pytest.raises(SystemExit) as error:
        played_to(RunResult(None, 8100, "", None), 9000)
    assert "8100" in str(error.value)
    assert "9000" in str(error.value)


def test_played_to_names_the_reason_a_run_stopped():
    with pytest.raises(SystemExit) as error:
        played_to(RunResult(-6, 9500, "", "guest trap at 001330F5"), 9000)
    assert "guest trap at 001330F5" in str(error.value)


@pytest.mark.game
def test_run_stops_as_soon_as_it_reaches_the_frame(headless):
    started = time.monotonic()
    result = run_game(60, until_frame=300)
    assert time.monotonic() - started < 30
    assert result.frames >= 300
    assert result.stop is None
