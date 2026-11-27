import pytest

from tools.project import XBE, load_project, verify_xbe


def test_verify_xbe_rejects_other_revision(tmp_path):
    other = tmp_path / "default.xbe"
    other.write_bytes(b"XBEH" + b"\0" * 60)
    with pytest.raises(SystemExit, match="XBE does not match"):
        verify_xbe(other, load_project())


def test_verify_xbe_reports_missing_file(tmp_path):
    with pytest.raises(SystemExit, match=str(tmp_path / "missing.xbe")):
        verify_xbe(tmp_path / "missing.xbe", load_project())


def test_verify_xbe_reports_broken_symlink(tmp_path):
    link = tmp_path / "default.xbe"
    link.symlink_to(tmp_path / "nowhere" / "default.xbe")
    with pytest.raises(SystemExit, match=str(link)):
        verify_xbe(link, load_project())


def test_verify_xbe_accepts_project_xbe():
    if not XBE.is_file():
        pytest.skip("game files are not available")
    verify_xbe(XBE, load_project())
