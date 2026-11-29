import pytest

from tools.prompts.build import HEADER, PALETTE_BYTES, fnv1a, patches, read_archive, render_header
from tools.prompts.textures import TARGETS, locate

pytestmark = pytest.mark.game


@pytest.fixture(scope="module")
def found():
    return patches()


def test_patches_stay_inside_a_texture(found):
    blocks = [locate(target)[:2] for target in TARGETS]
    for patch in found:
        assert any(offset <= patch.offset and patch.offset + patch.size <= offset + size + PALETTE_BYTES for offset, size in blocks)
        assert len(patch.data) == patch.size


def test_patch_hash_is_of_the_original_bytes(found):
    for patch in found:
        assert patch.original_fnv == fnv1a(read_archive(patch.file, patch.offset, patch.size))


def test_patches_change_something(found):
    for patch in found:
        assert patch.data != read_archive(patch.file, patch.offset, patch.size)


def test_generated_header_matches_the_tool(found):
    assert HEADER.read_text() == render_header(found)
