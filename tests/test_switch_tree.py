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


def test_buttons_follow_their_letters_by_default():
    assert "bool g_buttons_by_name = true;" in (SWITCH / "main.cpp").read_text()


def test_deploy_can_drop_the_saved_settings():
    deploy = (ROOT / "tools" / "switch" / "deploy.sh").read_text()
    assert 'reset-settings) ftp_curl -Q "DELE $SD_DIR/settings.toml" "$FTP_BASE/" > /dev/null ;;' in deploy
