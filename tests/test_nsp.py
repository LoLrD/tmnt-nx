import hashlib
import io
import os
import struct
from pathlib import Path

import pytest
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from PIL import Image

from tools.pipeline import GAME
from tools.switch import nsp


def fake_nro() -> bytes:
    segments = [os.urandom(0x1000) for _ in range(3)]
    text = bytearray(segments[0])
    text[0x10:0x80] = bytes(0x70)
    text[0x10:0x14] = b"NRO0"
    struct.pack_into("<I", text, 0x18, 0x3000)
    for index in range(3):
        struct.pack_into("<II", text, 0x20 + 8 * index, 0x1000 * index, 0x1000)
    struct.pack_into("<I", text, 0x38, 0x2000)
    text[0x40:0x60] = os.urandom(32)
    assets = bytearray(0x38)
    assets[0:4] = b"ASET"
    struct.pack_into("<QQ", assets, 24, 0x38, 0x4000)
    return bytes(text) + segments[1] + segments[2] + bytes(assets) + bytes(0x4000)


def pack(tmp_path: Path) -> tuple[bytes, dict]:
    game = tmp_path / "game"
    (game / "voice").mkdir(parents=True)
    (game / "default.xbe").write_bytes(b"XBEH" + os.urandom(70000))
    (game / "TMNT.DAT").write_bytes(os.urandom(200001))
    (game / "voice" / "se_e.afs").write_bytes(os.urandom(5000))
    keys = {"header_key": os.urandom(32), "key_area_key_application_00": os.urandom(16)}
    (tmp_path / "test.keys").write_text("".join(f"{name} = {value.hex()}\n" for name, value in keys.items()))
    (tmp_path / "tmnt.nro").write_bytes(fake_nro())
    Image.new("RGB", (64, 64), (40, 60, 80)).save(tmp_path / "icon.png")
    output = tmp_path / "out" / "tmnt-nx.nsp"
    code = nsp.main([
        "--keys", str(tmp_path / "test.keys"), "--output", str(output), "--nro", str(tmp_path / "tmnt.nro"),
        "--game", str(game), "--icon", str(tmp_path / "icon.png"),
    ])
    assert code == 0
    return output.read_bytes(), keys


def pfs0_files(data: bytes) -> dict[str, bytes]:
    assert data[:4] == b"PFS0"
    count, names_size = struct.unpack_from("<II", data, 4)
    names = 0x10 + 0x18 * count
    base = names + names_size
    files = {}
    for index in range(count):
        offset, size, name = struct.unpack_from("<QQI", data, 0x10 + 0x18 * index)
        end = data.index(b"\0", names + name)
        files[data[names + name:end].decode()] = data[base + offset:base + offset + size]
    return files


def nca_header(nca: bytes, key: bytes) -> bytes:
    out = bytearray()
    for sector in range(6):
        cipher = Cipher(algorithms.AES(key), modes.XTS(sector.to_bytes(16, "big"))).decryptor()
        out += cipher.update(nca[sector * 0x200:(sector + 1) * 0x200]) + cipher.finalize()
    return bytes(out)


def section(nca: bytes, header: bytes, keys: dict, index: int) -> bytes:
    start, end = (unit * 0x200 for unit in struct.unpack_from("<II", header, 0x240 + 0x10 * index))
    ecb = Cipher(algorithms.AES(keys["key_area_key_application_00"]), modes.ECB()).decryptor()
    key = (ecb.update(header[0x300:0x340]) + ecb.finalize())[0x20:0x30]
    upper = struct.unpack_from("<Q", header, 0x400 + 0x200 * index + 0x140)[0]
    ctr = Cipher(algorithms.AES(key), modes.CTR(struct.pack(">QQ", upper, start >> 4))).decryptor()
    return ctr.update(nca[start:end]) + ctr.finalize()


def romfs_image(nca: bytes, header: bytes, keys: dict, index: int) -> bytes:
    data_offset = struct.unpack_from("<Q", header, 0x400 + 0x200 * index + 0x18 + 0x18 * 5)[0]
    return section(nca, header, keys, index)[data_offset:]


def test_nsp_holds_three_ncas_named_by_their_hashes(tmp_path):
    package, keys = pack(tmp_path)
    files = pfs0_files(package)
    assert len(files) == 3
    for name, nca in files.items():
        assert name.split(".")[0] == hashlib.sha256(nca).hexdigest()[:32]
        header = nca_header(nca, keys["header_key"])
        assert header[0x200:0x204] == b"NCA3"
        assert struct.unpack_from("<Q", header, 0x210)[0] == nsp.TITLE_ID


def test_program_carries_the_program_and_the_game(tmp_path):
    package, keys = pack(tmp_path)
    program = max(pfs0_files(package).values(), key=len)
    header = nca_header(program, keys["header_key"])
    exefs = section(program, header, keys, 0)
    table_size, pfs0_offset, pfs0_size = struct.unpack_from("<QQQ", header, 0x400 + 0x38)
    assert hashlib.sha256(exefs[:table_size]).digest() == header[0x408:0x428]
    program_files = pfs0_files(exefs[pfs0_offset:pfs0_offset + pfs0_size])
    assert set(program_files) == {"main", "main.npdm"}
    main = program_files["main"]
    assert main[:4] == b"NSO0"
    for index in range(3):
        offset, _, size = struct.unpack_from("<III", main, 0x10 + 0x10 * index)
        assert hashlib.sha256(main[offset:offset + size]).digest() == main[0xA0 + 0x20 * index:0xC0 + 0x20 * index]
    image = romfs_image(program, header, keys, 1)
    for path in ("default.xbe", "TMNT.DAT", "voice/se_e.afs"):
        assert (tmp_path / "game" / path).read_bytes() in image
    assert nsp.MARKER_NAME.encode() in image
    assert b"game" in image


def test_control_carries_the_name_and_the_icon(tmp_path):
    package, keys = pack(tmp_path)
    files = pfs0_files(package)
    control = next(nca for name, nca in files.items() if nca_header(nca, keys["header_key"])[0x205] == 2)
    image = romfs_image(control, nca_header(control, keys["header_key"]), keys, 0)
    assert nsp.NAME.encode() in image
    assert b"\xff\xd8\xff" in image


def test_bad_key_file_is_refused(tmp_path):
    (tmp_path / "bad.keys").write_text("header_key = 00\n")
    assert nsp.main(["--keys", str(tmp_path / "bad.keys"), "--output", str(tmp_path / "x.nsp")]) == 1
    assert not (tmp_path / "x.nsp").exists()


@pytest.mark.game
def test_icon_is_the_title_screen_from_the_disc():
    icon = Image.open(io.BytesIO(nsp.icon_bytes(nsp.title_icon(GAME / "assets"))))
    assert icon.format == "JPEG"
    assert icon.size == (nsp.ICON_SIZE, nsp.ICON_SIZE)
    assert len(icon.getcolors(1 << 24)) > 1000
