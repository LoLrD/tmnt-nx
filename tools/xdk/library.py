import re
from pathlib import Path

from tools.xdk.unnamed import call_targets

ROOT = Path(__file__).resolve().parents[2]
STATUS_TABLE = ROOT / "docs" / "xdk-5788.md"
ROW = re.compile(r"^\| `0x([0-9A-F]{8})` \| \w+ \| (named|original|needs-hle) \|")
MMIO = re.compile(r"\[[^\]]*0xF[DE][0-9A-F]{6}\b[^\]]*\]")
PORT_IO = re.compile(r"^(?:in|out|insb|insd|outsb|outsd)\b")
SYMBOL = re.compile(r"^(\w+)\s*=\s*0x([0-9A-Fa-f]+)")
COMMENT_ADDRESS = re.compile(r"0x[0-9A-Fa-f]{5,8}")


def read_status_table() -> dict[int, str]:
    rows = [ROW.match(line) for line in STATUS_TABLE.read_text().splitlines()]
    return {int(row.group(1), 16): row.group(2) for row in rows if row}


def uses_hardware(instructions: list[str]) -> bool:
    return any(MMIO.search(text) or PORT_IO.match(text) for text in instructions)


def touches_hardware(functions: dict[int, list[str]], named: set[int], address: int) -> bool:
    pending, seen = [address], set()
    while pending:
        current = pending.pop()
        if current in seen or current in named or current not in functions:
            continue
        seen.add(current)
        if uses_hardware(functions[current]):
            return True
        pending.extend(call_targets(functions[current]))
    return False


def symbols_section(config_text: str) -> list[str]:
    lines = config_text.splitlines()
    start = lines.index("[symbols]") + 1
    end = next(index for index in range(start, len(lines)) if lines[index].startswith("["))
    return lines[start:end]


def hand_named_without_comment(config_text: str, found_by_signatures: dict[str, int]) -> list[str]:
    missing, previous = [], ""
    for line in symbols_section(config_text):
        symbol = SYMBOL.match(line)
        if symbol and int(symbol.group(2), 16) and found_by_signatures.get(symbol.group(1)) != int(symbol.group(2), 16):
            if not (previous.startswith("#") and COMMENT_ADDRESS.search(previous)):
                missing.append(symbol.group(1))
        previous = line
    return missing
