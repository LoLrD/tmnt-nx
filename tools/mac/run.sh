#!/usr/bin/env bash
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
OUT="$ROOT/out"

seconds="${1:-60}"
mkdir -p "$OUT/logs" "$OUT/saves"
cd "$OUT"
log="$OUT/logs/mac-$(date +%Y%m%d-%H%M%S).log"
marker="$log.timeout"

"$ROOT/build/mac/tmnt_recomp" "$ROOT/game" "$OUT/saves" >"$log" 2>&1 &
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
echo "log: $log (exit $code)"
exit "$code"
