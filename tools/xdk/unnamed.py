import re
import sys
import tomllib
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.pipeline import CONFIG, GENERATED, XBE
from tools.xdk.image import XbeImage

LIBRARY_SECTIONS = ("D3D", "DSOUND", "XGRPH", "XPP")
FUNCTION = re.compile(r"X86_FUNC\(__imp__sub_([0-9A-F]{8})\)")
INSTRUCTION = re.compile(r"\s*// ([0-9A-F]{8}) (.*)")
CALL = re.compile(r"call 0x([0-9A-F]{8})")
RET = re.compile(r"ret(?: 0x([0-9A-F]+))?$")


@dataclass(frozen=True)
class Unnamed:
    address: int
    section: str
    ret_bytes: int | None
    callers: list[int]


def scan_generated(generated: Path) -> tuple[dict[int, set[int]], dict[int, int]]:
    callers: dict[int, set[int]] = defaultdict(set)
    ret_bytes: dict[int, int] = {}
    for path in sorted(generated.glob("x86_recomp.*.cpp")):
        current = 0
        for line in path.read_text().splitlines():
            function = FUNCTION.match(line)
            if function:
                current = int(function.group(1), 16)
                continue
            instruction = INSTRUCTION.match(line)
            if not instruction:
                continue
            text = instruction.group(2)
            ret = RET.match(text)
            if ret:
                ret_bytes.setdefault(current, int(ret.group(1) or "0", 16))
            for target in CALL.findall(text):
                callers[int(target, 16)].add(current)
    return callers, ret_bytes


def named_addresses(config: Path) -> set[int]:
    return {address for address in tomllib.loads(config.read_text())["symbols"].values() if address}


def find_unnamed(generated: Path, config: Path, image: XbeImage) -> list[Unnamed]:
    callers, ret_bytes = scan_generated(generated)
    named = named_addresses(config)
    found = []
    for target in sorted(callers):
        section = image.section_of(target)
        game_callers = sorted(caller for caller in callers[target] if image.section_of(caller) == ".text")
        if section in LIBRARY_SECTIONS and target not in named and game_callers:
            found.append(Unnamed(target, section, ret_bytes.get(target), game_callers))
    return found


def main() -> None:
    found = find_unnamed(GENERATED, CONFIG, XbeImage(XBE))
    for item in found:
        shown = " ".join(f"{caller:06X}" for caller in item.callers[:6])
        ret = "?" if item.ret_bytes is None else f"{item.ret_bytes:#x}"
        print(f"{item.section:6s} {item.address:08X} ret {ret:5s} {len(item.callers):3d} callers: {shown}")
    print(f"{len(found)} unnamed library functions called from the game")


if __name__ == "__main__":
    main()
