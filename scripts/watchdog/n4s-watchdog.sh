#!/usr/bin/env bash
# N4S Box, step 1: watchdog. On any fault it removes our rules and leaves the plain
# bridge forwarding ("fail-open"). It never drops traffic because of the Box's own fault.
# Usage: n4s-watchdog.sh --wan IFACE --lan IFACE [--analysis-pid-file FILE] [--max-temp C] [--interval S] [--dry-run]
set -u

BR=br-n4s; TABLE=n4s; INTERVAL=2; MAX_TEMP=85; PIDFILE=""; WAN=""; LAN=""; DRY=0
LOG="${N4S_LOG:-/var/log/n4s-watchdog.log}"
while [ $# -gt 0 ]; do
  case "$1" in
    --wan) WAN="$2"; shift 2 ;; --lan) LAN="$2"; shift 2 ;;
    --analysis-pid-file) PIDFILE="$2"; shift 2 ;;
    --max-temp) MAX_TEMP="$2"; shift 2 ;; --interval) INTERVAL="$2"; shift 2 ;;
    --dry-run) DRY=1; shift ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done
[ -n "$WAN" ] && [ -n "$LAN" ] || { echo "give --wan and --lan" >&2; exit 2; }
log() { echo "$(date -Is) $*" | tee -a "$LOG" >&2; }

temp_c() { local f t; for f in /sys/class/thermal/thermal_zone*/temp; do
  [ -r "$f" ] && { t=$(cat "$f"); echo $((t/1000)); return; }; done; echo 0; }

problem() {   # prints the reason and returns 0 when something is wrong
  ip link show "$BR" >/dev/null 2>&1 || { echo "bridge missing"; return 0; }
  [ "$(cat /sys/class/net/"$WAN"/carrier 2>/dev/null || echo 0)" = 1 ] || [ "$(cat /sys/class/net/"$LAN"/carrier 2>/dev/null || echo 0)" = 1 ] || { echo "no link on either port"; return 0; }
  if [ -n "$PIDFILE" ]; then
    [ -r "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null || { echo "analysis process not running"; return 0; }
  fi
  [ "$(temp_c)" -lt "$MAX_TEMP" ] || { echo "temperature $(temp_c) C over limit $MAX_TEMP"; return 0; }
  # load check: the Box must keep up; a high load average on a 1-core budget means trouble
  local load cores; load=$(cut -d' ' -f1 /proc/loadavg); cores=$(nproc)
  awk -v l="$load" -v c="$cores" 'BEGIN{exit !(l > c*2)}' && { echo "load $load too high for $cores cores"; return 0; }
  return 1
}

failopen() {
  log "FAIL-OPEN: $1; removing rules, keeping plain bridge"
  if [ "$DRY" = 1 ]; then log "dry run: would delete table bridge $TABLE"; return; fi
  nft delete table bridge "$TABLE" 2>/dev/null || true
}

state=ok
while true; do
  if why=$(problem); then
    [ "$state" = ok ] && failopen "$why"
    state=open
  else
    if [ "$state" = open ]; then log "healthy again; rules stay off until restarted by hand (step 1 policy)"; state=ok_norules; fi
  fi
  sleep "$INTERVAL"
done
