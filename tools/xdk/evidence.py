import re
from dataclasses import dataclass

from capstone.x86 import X86_OP_IMM, X86_OP_MEM

from tools.xdk.image import XbeImage

ENTRY = re.compile(r"^(\w+)\s*=\s*(0x[0-9A-Fa-f]+|\d+)\s*(?:#(.*))?$")
ADDRESS = re.compile(r"0x([0-9A-Fa-f]{5,8})\b")
MASK = 0xFFFFFFFF


@dataclass(frozen=True)
class Claim:
    key: str
    value: int
    addresses: list[int]


def parse_claims(text: str, image: XbeImage) -> list[Claim]:
    claims = []
    for line in text.splitlines():
        entry = ENTRY.match(line)
        if not entry:
            continue
        cited = [int(address, 16) for address in ADDRESS.findall(entry.group(3) or "")]
        claims.append(Claim(entry.group(1), int(entry.group(2), 0), [a for a in cited if image.section_of(a)]))
    return claims


def operand_values(instruction) -> set[int]:
    values = set()
    for operand in instruction.operands:
        if operand.type == X86_OP_IMM:
            values.add(operand.imm & MASK)
        if operand.type == X86_OP_MEM:
            values.add(operand.mem.disp & MASK)
    return values


def multiplier(instruction) -> int:
    if instruction.mnemonic == "shl":
        return 1 << (instruction.operands[1].imm & 31)
    if instruction.mnemonic == "lea" and instruction.operands[1].mem.base == instruction.operands[1].mem.index:
        return instruction.operands[1].mem.scale + 1
    if instruction.mnemonic == "lea":
        return instruction.operands[1].mem.scale
    return 1


def dword_count(image: XbeImage, instruction) -> int | None:
    following = image.disassemble(instruction.address + instruction.size, 1)[0]
    if instruction.mnemonic == "mov" and following.mnemonic == "rep stosd":
        return (instruction.operands[1].imm & MASK) * 4
    return None


def supports(image: XbeImage, claim: Claim, bases: frozenset[int] = frozenset({0})) -> bool:
    cited = [image.disassemble(address, 1)[0] for address in claim.addresses]
    product = 1
    for instruction in cited:
        product *= multiplier(instruction)
        if dword_count(image, instruction) == claim.value:
            return True
        if any(value - claim.value in bases for value in operand_values(instruction)):
            return True
    return product == claim.value and product > 1
