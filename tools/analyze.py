import collections
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.project import ROOT, SDK, XBE, load_project, run_sdk_tool, verify_xbe

ANALYSIS = ROOT / "analysis"
SEEDS = ROOT / "config" / "seed_functions.json"
DISASM_SUMMARY = SDK / "tools" / "disasm" / "output" / "summary.json"
IDENTIFIED = SDK / "tools" / "func_id" / "output" / "identified_functions.json"


def summarize() -> None:
    summary = json.loads(DISASM_SUMMARY.read_text())
    print(f"functions: {summary['total_functions']} ({summary['functions_by_section']})")
    print(f"instructions: {summary['total_instructions']}, kernel imports: {summary['kernel_imports']}")
    categories = collections.Counter(entry["category"] for entry in json.loads(IDENTIFIED.read_text()))
    print("categories: " + ", ".join(f"{name} {count}" for name, count in categories.most_common()))


def main() -> None:
    verify_xbe(XBE, load_project())
    ANALYSIS.mkdir(exist_ok=True)
    xbe_json = ANALYSIS / "xbe.json"
    disasm_args = [str(XBE), "--analysis-json", str(xbe_json)]
    if SEEDS.is_file():
        disasm_args += ["--seed-functions", str(SEEDS)]
    steps = [
        ("xbe_parser", [str(XBE), "--json", str(xbe_json)], "xbe"),
        ("disasm", disasm_args, "disasm"),
        ("func_id", [str(XBE)], "func_id"),
        ("abi_analysis", [str(XBE)], "abi"),
    ]
    for name, args, log_name in steps:
        print(f"Running {name}", flush=True)
        run_sdk_tool(name, args, log_name)
    summarize()
    print(f"Analysis complete: {SDK / 'tools'}/{{disasm,func_id,abi_analysis}}/output")


if __name__ == "__main__":
    main()
