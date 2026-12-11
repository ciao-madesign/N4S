#!/usr/bin/env bash
# N4S Box, step 1: measurements. Run on a computer on the HOME side, through the Box.
# Needs: iperf3 and ping. Start `iperf3 -s` on a computer on the modem side first.
# Usage: measure.sh baseline|bridge|counters|soak --server IP [--board-ssh USER@IP] [--label TEXT] [--minutes N]
# Writes one line per test to results/bench.csv (created next to this script's repo root).
set -euo pipefail

MODE="${1:-}"; shift || true
SERVER=""; BOARD=""; LABEL=""; MINUTES=60
while [ $# -gt 0 ]; do
  case "$1" in
    --server) SERVER="$2"; shift 2 ;; --board-ssh) BOARD="$2"; shift 2 ;;
    --label) LABEL="$2"; shift 2 ;; --minutes) MINUTES="$2"; shift 2 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done
case "$MODE" in baseline|bridge|counters|soak) ;; *) echo "usage: $0 baseline|bridge|counters|soak --server IP [--board-ssh USER@IP] [--label TEXT] [--minutes N]" >&2; exit 2 ;; esac
[ -n "$SERVER" ] || { echo "give --server (the iperf3 server on the modem side)" >&2; exit 2; }
command -v iperf3 >/dev/null || { echo "iperf3 not installed" >&2; exit 1; }

OUT="$(cd "$(dirname "$0")/../.." && pwd)/results"; mkdir -p "$OUT"
CSV="$OUT/bench.csv"
[ -f "$CSV" ] || echo "date,mode,label,down_mbps,up_mbps,ping_avg_ms,ping_max_ms,loss_pct,board_temp_start_c,board_temp_end_c" > "$CSV"

board_temp() { [ -n "$BOARD" ] && ssh -o BatchMode=yes "$BOARD" 'cat /sys/class/thermal/thermal_zone0/temp' 2>/dev/null | awk '{printf "%d",$1/1000}' || echo ""; }
mbps() { python3 -I -c 'import json,sys;d=json.load(sys.stdin);print(round(d["end"]["sum_received"]["bits_per_second"]/1e6,1))'; }

T0=$(board_temp)
SECS=30; [ "$MODE" = soak ] && SECS=$((MINUTES*60))
DOWN=$(iperf3 -c "$SERVER" -R -t "$SECS" -J | mbps)
UP=$(iperf3 -c "$SERVER" -t "$SECS" -J | mbps)
PING=$(ping -c 100 -i 0.2 -q "$SERVER" | tail -2)
LOSS=$(echo "$PING" | grep -o '[0-9.]*% packet loss' | cut -d'%' -f1)
AVG=$(echo "$PING" | grep -o '= .*' | cut -d/ -f2); MAX=$(echo "$PING" | grep -o '= .*' | cut -d/ -f3)
T1=$(board_temp)

echo "$(date -Is),$MODE,${LABEL//,/ },$DOWN,$UP,$AVG,$MAX,$LOSS,$T0,$T1" | tee -a "$CSV"
echo "saved to $CSV"
