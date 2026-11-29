import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.pipeline import CONFIG, GENERATED


def stale(config_time: float, generated_time: float) -> bool:
    return generated_time < config_time


def main() -> None:
    if stale(CONFIG.stat().st_mtime, (GENERATED / "x86_func_mapping.cpp").stat().st_mtime):
        raise SystemExit(f"{GENERATED} is older than {CONFIG}: run .venv/bin/python tools/recomp.py")


if __name__ == "__main__":
    main()
