import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

from tools.pipeline import CONFIG, GENERATED

ROOT = Path(__file__).resolve().parents[1]
KNOWN_ENTRIES = (0x000F9CB7, 0x000F9C43, 0x00184FF0, 0x001CCE18, 0x00124C60)


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


@pytest.fixture(scope="module")
def generated():
    result = subprocess.run([sys.executable, "tools/recomp.py"], cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == 0, result.stdout[-3000:] + result.stderr[-3000:]
    return GENERATED


def test_every_partition_is_written(generated):
    partitions = tomllib.loads(CONFIG.read_text())["xbe"]["partitions"]
    assert [i for i in range(partitions) if not (generated / f"x86_recomp.{i}.cpp").is_file()] == []
    assert (generated / "x86_recomp_shared.h").is_file()
    assert (generated / "image_symbols.h").is_file()


def test_known_entry_points_are_functions(generated):
    mapping = (generated / "x86_func_mapping.cpp").read_text().upper()
    assert [hex(address) for address in KNOWN_ENTRIES if f"{address:08X}" not in mapping] == []


def test_function_count_is_plausible(generated):
    assert (generated / "x86_func_mapping.cpp").read_text().count("sub_") >= 10000


def test_generated_code_is_not_tracked(generated):
    assert git("ls-files", "game/generated").stdout == ""
    assert git("status", "--porcelain", "game/generated").stdout == ""
