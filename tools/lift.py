import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.project import ROOT, SDK, XBE, load_project, require_fresh_analysis, run_sdk_tool, verify_xbe

GENERATED = ROOT / "generated"
MANUAL = ROOT / "src" / "recomp_manual.c"
ANALYSIS_OUTPUTS = [
    SDK / "tools" / "disasm" / "output" / "functions.json",
    SDK / "tools" / "func_id" / "output" / "identified_functions.json",
    SDK / "tools" / "abi_analysis" / "output" / "abi_functions.json",
]


def main() -> None:
    project = load_project()
    verify_xbe(XBE, project)
    require_fresh_analysis(XBE, ANALYSIS_OUTPUTS)
    started = time.monotonic()
    run_sdk_tool(
        "recomp",
        [
            str(XBE),
            "--all",
            "--game-name", project["title"],
            "--split", "250",
            "--output-dir", str(GENERATED),
            "--gen-dir", str(GENERATED / "gen"),
            "--exclude-manual", os.path.relpath(MANUAL, SDK),
        ],
        "lift",
    )
    chunks = sorted((GENERATED / "gen").glob("recomp_*.c"))
    print(f"Lift complete in {time.monotonic() - started:.0f} s: {len(chunks)} C files in {GENERATED / 'gen'}")


if __name__ == "__main__":
    main()
