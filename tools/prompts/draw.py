import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.prompts.textures import Target

FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
SCALE = 8
FACE = (236, 236, 236, 255)
INK = (24, 24, 24, 255)
CLEAR = (0, 0, 0, 0)
PANEL = (0, 0, 0, 255)
PANEL_EDGE = (0, 220, 0, 255)
BODY = (58, 58, 58, 255)
GRIP = (150, 150, 150, 255)
SCREEN = (12, 12, 12, 255)

SELECT = {"menu": (381, 422), "oppad": (382, 422), "stage_sel": (394, 416)}
SELECT_RADIUS = 13
BUBBLES = {
    ("menu", 15): [(*SELECT["menu"], SELECT_RADIUS, "A")],
    ("oppad", 18): [(*SELECT["oppad"], SELECT_RADIUS, "A")],
    ("stage_sel", 17): [(*SELECT["stage_sel"], SELECT_RADIUS, "A")],
    ("pause", 4): [(72, 148, 15, "A"), (143, 147, 14, "B")],
    ("oppad", 0): [(72, 148, 15, "A"), (143, 147, 14, "B")],
    ("option", 0): [(72, 148, 15, "A"), (143, 147, 14, "B")],
    ("option", 14): [(23, 15, 13, "A")],
    ("db_data", 1): [(24, 16, 15, "B")],
}
TRIGGERS = {("oppad", 9): 14, ("oppad", 14): 12}
LABELS = {("oppad", 7): "ZL", ("oppad", 17): "ZR"}
CONSOLE_PANEL = (266, 98, 462, 392)


def key(target: Target) -> tuple[str, int]:
    return target.entry.removesuffix("_xbox.txd"), target.image


def letter_tile(size: int, text: str, ink: tuple, height: float) -> Image.Image:
    tile = Image.new("RGBA", (size * SCALE, size * SCALE), CLEAR)
    font = ImageFont.truetype(FONT, int(size * SCALE * height))
    ImageDraw.Draw(tile).text((size * SCALE / 2, size * SCALE / 2), text, font=font, fill=ink, anchor="mm")
    return tile


def bubble(image: Image.Image, x: int, y: int, radius: int, letter: str) -> None:
    size = radius * 2
    tile = Image.new("RGBA", (size * SCALE, size * SCALE), CLEAR)
    pen = ImageDraw.Draw(tile)
    pen.ellipse((0, 0, size * SCALE - 1, size * SCALE - 1), fill=INK)
    pen.ellipse((SCALE, SCALE, (size - 1) * SCALE - 1, (size - 1) * SCALE - 1), fill=FACE)
    tile.alpha_composite(letter_tile(size, letter, INK, 0.7))
    small = tile.resize((size, size), Image.LANCZOS)
    image.paste(small, (x - radius, y - radius), small.getchannel("A").point(lambda value: 255 if value > 96 else 0))


def keep_left(image: Image.Image, width: int) -> None:
    image.paste(image.getpixel((image.width - 1, 0)), (width, 0, image.width, image.height))


def label(image: Image.Image, text: str) -> None:
    image.paste(CLEAR, (0, 0, image.width, image.height))
    tile = Image.new("RGBA", (image.width * SCALE, image.height * SCALE), CLEAR)
    font = ImageFont.truetype(FONT, int(image.width * SCALE * 0.62))
    ImageDraw.Draw(tile).text((tile.width / 2, tile.height / 2), text, font=font, fill=FACE, anchor="mm")
    small = tile.resize(image.size, Image.LANCZOS)
    image.paste(small, (0, 0), small.getchannel("A").point(lambda value: 255 if value > 96 else 0))


def joycon(pen: ImageDraw.ImageDraw, box: tuple[int, int, int, int], stick_high: bool) -> None:
    left, top, right, bottom = box
    pen.rounded_rectangle(box, radius=10, fill=GRIP, outline=INK)
    middle = (left + right) // 2
    stick = top + 22 if stick_high else top + 50
    pad = top + 50 if stick_high else top + 22
    pen.ellipse((middle - 7, stick - 7, middle + 7, stick + 7), fill=BODY, outline=INK)
    for dx, dy in ((0, -6), (0, 6), (-6, 0), (6, 0)):
        pen.ellipse((middle + dx - 2, pad + dy - 2, middle + dx + 2, pad + dy + 2), fill=BODY)


def console(image: Image.Image) -> None:
    pen = ImageDraw.Draw(image)
    pen.rounded_rectangle(CONSOLE_PANEL, radius=14, fill=PANEL, outline=PANEL_EDGE, width=2)
    left, top = CONSOLE_PANEL[0] + 12, CONSOLE_PANEL[1] + 44
    joycon(pen, (left, top, left + 28, top + 100), True)
    pen.rectangle((left + 28, top, left + 144, top + 100), fill=BODY, outline=INK)
    pen.rectangle((left + 36, top + 8, left + 136, top + 92), fill=SCREEN)
    joycon(pen, (left + 144, top, left + 172, top + 100), False)
    edge = top + 176
    pen.rounded_rectangle((left, edge, left + 172, edge + 22), radius=8, fill=BODY, outline=INK)
    font = ImageFont.truetype(FONT, 13)
    for x, text in ((left + 14, "ZL"), (left + 46, "L"), (left + 126, "R"), (left + 158, "ZR")):
        pen.rounded_rectangle((x - 13, edge - 12, x + 13, edge + 2), radius=4, fill=GRIP, outline=INK)
        pen.text((x, edge - 5), text, font=font, fill=INK, anchor="mm")


def redraw(target: Target, original: Image.Image) -> Image.Image:
    image = original.copy()
    name = key(target)
    if name == ("oppad", 18):
        console(image)
    for x, y, radius, letter in BUBBLES.get(name, []):
        bubble(image, x, y, radius, letter)
    if name in TRIGGERS:
        keep_left(image, TRIGGERS[name])
    if name in LABELS:
        label(image, LABELS[name])
    return image
