import pytest
from PIL import Image

from tools.frames import difference, frame_at
from tools.pipeline import ROOT
from tools.run import played_to, run_game

MENU_SCRIPT = ROOT / "tools" / "scripts" / "menu.pad"
SKIP_SCRIPT = ROOT / "tools" / "scripts" / "skip.pad"
MENU_FRAME = 4900
MENU_END = MENU_FRAME + 200
MENU_SECONDS = 90


def test_difference_of_equal_frames_is_zero():
    image = Image.new("RGB", (4, 4), (10, 20, 30))
    assert difference(image, image) == 0


def test_difference_is_the_mean_channel_distance():
    assert difference(Image.new("RGB", (2, 2), (0, 0, 0)), Image.new("RGB", (2, 2), (30, 0, 0))) == 10


@pytest.mark.game
def test_start_on_the_title_screen_opens_the_menu(headless):
    played_to(run_game(MENU_SECONDS, {"REF": "100"}, SKIP_SCRIPT, until_frame=MENU_END), MENU_END)
    idle = frame_at(MENU_FRAME)
    played_to(run_game(MENU_SECONDS, {"REF": "100"}, MENU_SCRIPT, until_frame=MENU_END), MENU_END)
    assert difference(idle, frame_at(MENU_FRAME)) > 20
