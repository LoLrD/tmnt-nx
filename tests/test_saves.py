import pytest

from tools.frames import difference, frame_at
from tools.pipeline import ROOT
from tools.run import RUN_DIR, run_game

SAVE_SCRIPT = ROOT / "tools" / "scripts" / "save.pad"
SETTINGS_SCRIPT = ROOT / "tools" / "scripts" / "sound_settings.pad"
SAVE_SECONDS = 90
SETTINGS_FRAME = 7000
SAVE_FILE = "tmnt.xsv"


def settings_frame(keep_hdd):
    assert run_game(SAVE_SECONDS, {"REF": "500"}, SETTINGS_SCRIPT, keep_hdd=keep_hdd).stop is None
    return frame_at(SETTINGS_FRAME)


@pytest.mark.game
def test_a_save_is_written_and_read_back(headless):
    fresh = settings_frame(False)
    run_game(SAVE_SECONDS, {"REF": "500"}, SAVE_SCRIPT)
    saved = [path for path in (RUN_DIR / "hdd").rglob(SAVE_FILE) if path.stat().st_size]
    assert saved != []
    written = saved[0].read_bytes()
    resumed = settings_frame(True)
    assert difference(fresh, resumed) > 0.05
    assert saved[0].read_bytes() == written
    assert difference(fresh, settings_frame(False)) < 0.02
