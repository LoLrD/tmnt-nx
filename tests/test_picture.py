import math

import pytest
from PIL import Image

from tools.data.afs import entries
from tools.data.pitxd import images, to_rgba
from tools.frames import frame_at, palette
from tools.pipeline import ROOT
from tools.run import run_game

LOGO_TEXTURE = ("TMNT.DAT", "title.txd", 2)
LOGO_BOX = (140, 45, 510, 215)
OPAQUE = 255


def texture(archive, name, index):
    data = (ROOT / "game" / "assets" / archive).read_bytes()
    table, names = entries(data)
    offset, size = table[names.index(name)]
    return to_rgba(*images(data[offset:offset + size])[index][1:])


def texture_palette(source, count):
    counted = texture(*source).getcolors(1 << 20)
    solid = sorted(((number, colour[:3]) for number, colour in counted if colour[3] == OPAQUE), reverse=True)
    return [colour for _, colour in solid[:count]]


def colour_distance(seen, expected):
    return sum(min(math.dist(colour, other) for other in seen) for colour in expected) / len(expected)


def test_palette_returns_the_most_common_colours_of_a_box():
    image = Image.new("RGB", (10, 10), (1, 2, 3))
    image.paste((200, 0, 0), (0, 0, 4, 10))
    assert palette(image, (0, 0, 10, 10), 2) == [(1, 2, 3), (200, 0, 0)]


def test_colour_distance_is_zero_when_every_expected_colour_is_seen():
    assert colour_distance([(1, 2, 3), (9, 9, 9)], [(9, 9, 9)]) == 0


@pytest.mark.game
def test_title_logo_has_the_colours_of_its_texture(headless):
    run_game(90, {"REF": "500"})
    assert colour_distance(palette(frame_at(6000), LOGO_BOX, 64), texture_palette(LOGO_TEXTURE, 8)) < 24
