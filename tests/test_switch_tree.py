from tools.pipeline import ROOT, XBE_SHA1

SWITCH = ROOT / "switch"


def host_sources() -> str:
    return "".join(path.read_text() for path in sorted(SWITCH.glob("*.cpp")))


def test_host_uses_our_folder_on_the_card():
    sources = host_sources()
    assert "sdmc:/switch/shadow" not in sources
    assert "sdmc:/switch/tmnt" in sources


def test_nacp_carries_our_name():
    cmake = (SWITCH / "CMakeLists.txt").read_text()
    assert 'NAME "TMNT (Xbox recomp)"' in cmake
    assert "Shadow the Hedgehog" not in cmake


def test_host_accepts_only_our_image():
    assert f'kSha1 = "{XBE_SHA1}"' in host_sources()


def test_device_hook_holds_the_ports_lock():
    hook = (ROOT / "game" / "src" / "game" / "hooks.cpp").read_text()
    assert "lock(xapi::PortsLock())" in hook


def test_log_rotation_keeps_our_log():
    assert '{"tmnt", "prof"}' in host_sources()


def test_no_guest_priority_leaves_the_allowed_range():
    threads = (ROOT / "sdk" / "runtime" / "kernel" / "threads.cpp").read_text()
    assert "0x3F" not in threads[threads.index("void ApplyPriority") :]
