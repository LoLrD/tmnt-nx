import argparse
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.pipeline import GAME, ROOT

RUN_DIR = ROOT / "out" / "run"
HEADLESS = ROOT / "build" / "mac" / "tmnt_headless"
FRAME = re.compile(r"renderer: frame (\d+)")
ERROR = re.compile(r"^\[[^\]]*\] error: (.*)$", re.M)


@dataclass
class RunResult:
    returncode: int | None
    frames: int
    log: str
    stop: str | None


def frames_in(log: str) -> int:
    found = FRAME.findall(log)
    return int(found[-1]) if found else 0


def stop_reason(log: str) -> str | None:
    found = ERROR.search(log)
    return found.group(1) if found else None


def read_log() -> str:
    return "".join(path.read_text(errors="replace") for path in sorted((RUN_DIR / "logs").glob("*.log")))


def finish(process: subprocess.Popen, seconds: float) -> int | None:
    try:
        return process.wait(timeout=seconds)
    except subprocess.TimeoutExpired:
        process.terminate()
    try:
        process.wait(timeout=3)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()
    return None


def run_game(seconds: float, env: dict[str, str] = {}) -> RunResult:
    if not HEADLESS.is_file():
        raise SystemExit(f"{HEADLESS} is missing: run bash tools/mac/build.sh")
    shutil.rmtree(RUN_DIR, ignore_errors=True)
    RUN_DIR.mkdir(parents=True)
    with open(RUN_DIR / "run.out", "wb") as output:
        process = subprocess.Popen(
            [str(HEADLESS), str(GAME / "assets")], cwd=RUN_DIR, stdout=output, stderr=subprocess.STDOUT, env={**os.environ, **env}
        )
        returncode = finish(process, seconds)
    log = read_log()
    return RunResult(returncode, frames_in(log), log, stop_reason(log))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=30)
    parser.add_argument("--ref", type=int)
    parser.add_argument("--script", type=Path)
    arguments = parser.parse_args()
    env = {}
    if arguments.ref:
        env["REF"] = str(arguments.ref)
    if arguments.script:
        env["SCRIPT"] = str(arguments.script.resolve())
    result = run_game(arguments.seconds, env)
    print(f"exit: {result.returncode}  frames: {result.frames}  stop: {result.stop}")
    print("\n".join(result.log.splitlines()[-20:]))


if __name__ == "__main__":
    main()
