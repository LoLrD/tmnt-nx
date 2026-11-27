import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SDK = ROOT / "sdk"
XBE = ROOT / "game" / "default.xbe"
LOGS = ROOT / "logs"


def load_project() -> dict:
    return json.loads((ROOT / "config" / "project.json").read_text())


def verify_xbe(xbe: Path, project: dict) -> None:
    if not xbe.is_file():
        raise SystemExit(f"XBE not found: {xbe} (check the game symlink)")
    digest = hashlib.sha1(xbe.read_bytes()).hexdigest()
    if digest != project["xbe_sha1"]:
        raise SystemExit(
            f"XBE does not match the project: {xbe} has SHA-1 {digest}, "
            f"expected {project['xbe_sha1']}"
        )


def run_sdk_tool(name: str, args: list[str], log_name: str) -> None:
    LOGS.mkdir(exist_ok=True)
    log_path = LOGS / f"{log_name}.txt"
    with log_path.open("w") as log:
        result = subprocess.run(
            [sys.executable, "-m", f"tools.{name}", *args],
            cwd=SDK,
            stdout=log,
            stderr=subprocess.STDOUT,
        )
    if result.returncode:
        raise SystemExit(f"tools.{name} failed with code {result.returncode}; see {log_path}")
