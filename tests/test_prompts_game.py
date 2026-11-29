import pytest

from tools.frames import frame_at
from tools.pipeline import ROOT
from tools.run import played_to, run_game

MENU_SCRIPT = ROOT / "tools" / "scripts" / "main_menu.pad"
MENU_FRAME = 3100
MENU_END = MENU_FRAME + 100
MENU_SECONDS = 90
BUBBLE = (455, 392, 495, 428)


def share(image, box, wanted) -> float:
    pixels = image.convert("RGB").crop(box).get_flattened_data()
    return sum(1 for pixel in pixels if wanted(*pixel)) / len(pixels)


def xbox_green(red: int, green: int, blue: int) -> bool:
    return green > 170 and red < 170 and blue < 90


def switch_face(red: int, green: int, blue: int) -> bool:
    return min(red, green, blue) > 200


@pytest.mark.game
def test_main_menu_shows_the_switch_bubble(headless):
    played_to(run_game(MENU_SECONDS, {"REF": "100"}, MENU_SCRIPT, until_frame=MENU_END), MENU_END)
    menu = frame_at(MENU_FRAME)
    assert share(menu, BUBBLE, switch_face) > 0.15
    assert share(menu, BUBBLE, xbox_green) < 0.05
