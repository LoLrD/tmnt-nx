import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.prompts.textures import Target

FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
WIDE_FONT = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
ART = Path(__file__).resolve().parent / "art"
TILE = 256
HALO = 5
RIM = (232, 232, 232, 255)
BADGE = (50, 50, 54, 255)
FACE = (255, 255, 255, 255)
CLEAR = (0, 0, 0, 0)
GLOW = (0, 220, 0, 255)
INK = (0, 0, 0, 255)

SELECT = (10, 13)
POPUP = [(75, 147, 10, 12, "A"), (143, 147, 11, 13, "B")]
BUBBLES = {
    ("menu", 15): [(380, 421, 12, 15, "A")],
    ("oppad", 18): [(382, 422, *SELECT, "A")],
    ("stage_sel", 17): [(394, 416, *SELECT, "A")],
    ("pause", 4): POPUP,
    ("oppad", 0): POPUP,
    ("option", 0): POPUP,
    ("option", 14): [(23, 15, 10, 12, "A")],
    ("db_data", 1): [(24, 16, 11, 14, "B", 1)],
}
CHOICES = {("chrsel_sl", 10), ("chrsel_sl", 12)}
CHOICE_OLD = [(68, 138, 91, 165), (136, 138, 159, 166)]
CHOICE = [(78, 151, 10, 12, "A"), (147, 151, 10, 12, "B")]
GLYPHS = {
    ("oppad", 9): ("R", (64, 16), (12, 12)),
    ("oppad", 14): ("L", (64, 16), (12, 12)),
    ("oppad", 7): ("ZL", (32, 16), (27, 12)),
    ("oppad", 17): ("ZR", (32, 16), (27, 12)),
}
CONSOLE_PANEL = (262, 96, 472, 394)
CONSOLE_FRONT = (266, 120, 470, 239)
CONSOLE_TOP = (266, 276, 470, 339)


def key(target: Target) -> tuple[str, int]:
    return target.entry.removesuffix(".txd").removesuffix("_xbox"), target.image


def inside(x: int, y: int, cx: int, cy: int, rx: float, ry: float) -> bool:
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1


def outside(image: Image.Image, x: int, y: int, cx: int, cy: int, rx: int, ry: int) -> tuple[int, int, int, int]:
    reach = math.hypot((x - cx) / rx, (y - cy) / ry) or 1
    stretch = (1 + 2 / rx) / reach
    across = min(max(round(cx + (x - cx) * stretch), 0), image.width - 1)
    down = min(max(round(cy + (y - cy) * stretch), 0), image.height - 1)
    return image.getpixel((across, down))


def erase(image: Image.Image, cx: int, cy: int, rx: int, ry: int) -> None:
    before = image.copy()
    for y in range(max(0, cy - ry), min(image.height, cy + ry + 1)):
        for x in range(cx - rx, cx + rx + 1):
            if inside(x, y, cx, cy, rx + 0.5, ry + 0.5):
                image.putpixel((x, y), outside(before, x, y, cx, cy, rx, ry))


def badge(letter: str, size: tuple[int, int]) -> Image.Image:
    tile = Image.new("RGBA", (TILE, TILE), CLEAR)
    pen = ImageDraw.Draw(tile)
    pen.ellipse((2, 2, TILE - 3, TILE - 3), fill=RIM)
    pen.ellipse((24, 24, TILE - 25, TILE - 25), fill=BADGE)
    pen.text((TILE / 2, TILE / 2), letter, font=ImageFont.truetype(FONT, 150), fill=FACE, anchor="mm")
    return tile.resize(size, Image.LANCZOS)


def bubble(image: Image.Image, cx: int, cy: int, rx: int, ry: int, letter: str, left: int = 0) -> None:
    erase(image, cx, cy, rx + 1, ry + 1)
    image.alpha_composite(badge(letter, (2 * rx + 1, 2 * ry + 1)), (cx - left - rx, cy - ry))


def glyphs(image: Image.Image, text: str, canvas: tuple[int, int], fitted: tuple[int, int]) -> None:
    tile = Image.new("RGBA", (TILE * len(text), TILE), CLEAR)
    ImageDraw.Draw(tile).text((tile.width / 2, TILE / 2), text, font=ImageFont.truetype(WIDE_FONT, 150), fill=FACE, anchor="mm")
    word = tile.crop(tile.getbbox()).resize(fitted, Image.LANCZOS)
    page = Image.new("RGBA", canvas, CLEAR)
    page.alpha_composite(word, ((canvas[0] - fitted[0]) // 2, (canvas[1] - fitted[1]) // 2))
    image.paste(page.resize(image.size, Image.LANCZOS), (0, 0))


def is_backdrop(pixel: tuple[int, int, int, int]) -> bool:
    red, green, blue, _ = pixel
    return 60 < green < 200 and green > 1.6 * red and green > 1.6 * blue


def backdrop(image: Image.Image, box: tuple[int, int, int, int]) -> None:
    left, top, right, bottom = box
    for y in range(top, bottom):
        row = [image.getpixel((x, y)) for x in range(right, right + 9)]
        plain = sorted(pixel for pixel in row if is_backdrop(pixel)) or sorted(row)
        image.paste(plain[len(plain) // 2], (left, y, right, y + 1))


def halo(shape: Image.Image) -> Image.Image:
    alpha = shape.getchannel("A").point(lambda value: 255 if value > 40 else 0)
    ring = ImageChops.subtract(alpha.filter(ImageFilter.MaxFilter(2 * HALO + 1)), alpha.filter(ImageFilter.MaxFilter(2 * HALO - 1)))
    glow = Image.new("RGBA", shape.size, GLOW)
    glow.putalpha(ring)
    return glow


def place(image: Image.Image, art: str, box: tuple[int, int, int, int]) -> None:
    left, top, right, bottom = box
    shape = Image.new("RGBA", (right - left + 4 * HALO, bottom - top + 4 * HALO), CLEAR)
    shape.alpha_composite(Image.open(ART / art).resize((right - left, bottom - top), Image.LANCZOS), (2 * HALO, 2 * HALO))
    image.alpha_composite(halo(shape), (left - 2 * HALO, top - 2 * HALO))
    image.alpha_composite(shape, (left - 2 * HALO, top - 2 * HALO))


def console(image: Image.Image) -> None:
    backdrop(image, CONSOLE_PANEL)
    place(image, "switch_front.png", CONSOLE_FRONT)
    place(image, "switch_top.png", CONSOLE_TOP)


def choice(image: Image.Image) -> None:
    for box in CHOICE_OLD:
        image.paste(INK, box)
    for cx, cy, rx, ry, letter in CHOICE:
        image.alpha_composite(badge(letter, (2 * rx + 1, 2 * ry + 1)), (cx - rx, cy - ry))


def redraw(target: Target, original: Image.Image) -> Image.Image:
    image = original.copy()
    name = key(target)
    if name == ("oppad", 18):
        console(image)
    if name in CHOICES:
        choice(image)
    for spot in BUBBLES.get(name, []):
        bubble(image, *spot)
    if name in GLYPHS:
        glyphs(image, *GLYPHS[name])
    return image
