import pytest

from PIL import ImageChops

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


def switch_badge(red: int, green: int, blue: int) -> bool:
    return 30 < red < 120 and abs(red - green) < 20 and abs(green - blue) < 20


@pytest.mark.game
def test_main_menu_shows_the_switch_bubble(headless):
    played_to(run_game(MENU_SECONDS, {"REF": "100"}, MENU_SCRIPT, until_frame=MENU_END), MENU_END)
    menu = frame_at(MENU_FRAME)
    assert share(menu, BUBBLE, switch_badge) > 0.1
    assert share(menu, BUBBLE, xbox_green) < 0.05


SETTINGS_SCRIPT = ROOT / "tools" / "scripts" / "controller_settings.pad"
DASH_FRAME = 4750
IDLE_FRAME = 4250
SETTINGS_END = 4800
LEFT_SHOULDER = (336, 278, 373, 296)
OLD_LEFT_TRIGGER = (378, 266, 396, 306)


def lit(frame: int, box) -> bool:
    change = ImageChops.difference(frame_at(frame).crop(box), frame_at(IDLE_FRAME).crop(box)).convert("L")
    return change.point(lambda value: 255 if value > 60 else 0).getbbox() is not None


@pytest.mark.game
def test_controller_screen_points_at_the_switch_shoulder(headless):
    played_to(run_game(MENU_SECONDS + 60, {"REF": "50"}, SETTINGS_SCRIPT, until_frame=SETTINGS_END), SETTINGS_END)
    assert lit(DASH_FRAME, LEFT_SHOULDER)
    assert not lit(DASH_FRAME, OLD_LEFT_TRIGGER)
