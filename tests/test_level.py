import pytest

from tools.frames import difference, frame_at, lit_share
from tools.pipeline import ROOT
from tools.run import run_game

LEVEL_SCRIPT = ROOT / "tools" / "scripts" / "level1.pad"
IDLE_SCRIPT = ROOT / "tools" / "scripts" / "level1_idle.pad"
LEVEL_SECONDS = 150
LEVEL_START = 16500
LEVEL_FRAMES = range(LEVEL_START + 60, LEVEL_START + 661, 120)


def level_frames(result):
    assert result.stop is None
    return [frame_at(number) for number in LEVEL_FRAMES]


@pytest.mark.game
def test_player_moves_and_attacks_in_the_first_level(headless):
    idle = level_frames(run_game(LEVEL_SECONDS, {"REF": "120"}, IDLE_SCRIPT))
    played = level_frames(run_game(LEVEL_SECONDS, {"REF": "120"}, LEVEL_SCRIPT))
    assert len(played) >= 5
    assert max(difference(a, b) for a, b in zip(idle, played)) > 8
    assert all(lit_share(frame) > 0.2 for frame in played)
