import subprocess

import pytest

from tools.pipeline import ROOT
from tools.switch.freshness import stale


@pytest.mark.switch
def test_switch_host_compiles():
    assert subprocess.run(["bash", "tools/switch/build.sh", "check"], cwd=ROOT).returncode == 0


def test_stale_generated_code_stops_the_build():
    assert stale(config_time=200.0, generated_time=100.0)
    assert not stale(config_time=100.0, generated_time=200.0)
