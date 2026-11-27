import pytest
from PIL import Image

from tools.frames import difference, frame_at
from tools.pipeline import ROOT
from tools.run import run_game

MENU_SCRIPT = ROOT / "tools" / "scripts" / "menu.pad"


def test_difference_of_equal_frames_is_zero():
    image = Image.new("RGB", (4, 4), (10, 20, 30))
    assert difference(image, image) == 0


def test_difference_is_the_mean_channel_distance():
    assert difference(Image.new("RGB", (2, 2), (0, 0, 0)), Image.new("RGB", (2, 2), (30, 0, 0))) == 10


@pytest.mark.game
def test_start_on_the_title_screen_opens_the_menu(headless):
    run_game(90, {"REF": "500"})
    idle = frame_at(8000)
    run_game(90, {"REF": "500"}, MENU_SCRIPT)
    assert difference(idle, frame_at(8000)) > 20
