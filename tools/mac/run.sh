#!/usr/bin/env bash
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

seconds="${1:-60}"
mkdir -p out/logs out/saves
log="out/logs/mac-$(date +%Y%m%d-%H%M%S).log"
marker="$log.timeout"

build/mac/tmnt_recomp game out/saves >"$log" 2>&1 &
game=$!
(
  exec 2>/dev/null
  sleep "$seconds"
  touch "$marker"
  kill -TERM "$game" 2>/dev/null
  sleep 2
  kill -KILL "$game" 2>/dev/null
) &
watcher=$!

wait "$game"
code=$?
pkill -P "$watcher" 2>/dev/null
kill "$watcher" 2>/dev/null
wait "$watcher" 2>/dev/null
if [[ -e "$marker" ]]; then
  rm -f "$marker"
  code=124
fi

tail -n 40 "$log"
echo "log: $ROOT/$log (exit $code)"
exit "$code"
