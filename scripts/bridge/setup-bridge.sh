#!/usr/bin/env bash
# N4S Box, step 1: two-port bridge with counters only.
# Usage: setup-bridge.sh up|down|status --wan IFACE --lan IFACE [--ip CIDR] [--dry-run]
# WAN = port toward the modem, LAN = port toward the home network.
# Runtime only: a reboot returns the board to its normal state.
set -euo pipefail

BR=br-n4s
TABLE=n4s
BRIDGE_RULES="${BRIDGE_RULES:-1}"   # 0 = plain bridge, no rules (for the baseline test)
DRY=0; WAN=""; LAN=""; IP=""; CMD="${1:-}"; shift || true

while [ $# -gt 0 ]; do
  case "$1" in
    --wan) WAN="$2"; shift 2 ;;
    --lan) LAN="$2"; shift 2 ;;
    --ip) IP="$2"; shift 2 ;;
    --dry-run) DRY=1; shift ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done

run() { if [ "$DRY" = 1 ]; then echo "+ $*"; else "$@"; fi; }
need_ports() { [ -n "$WAN" ] && [ -n "$LAN" ] || { echo "give --wan and --lan" >&2; exit 2; }
  [ "$WAN" != "$LAN" ] || { echo "wan and lan must differ" >&2; exit 2; }; }
[ "$DRY" = 1 ] || [ "$(id -u)" = 0 ] || { echo "run as root (or use --dry-run)" >&2; exit 1; }

case "$CMD" in
  up)
    need_ports
    for i in "$WAN" "$LAN"; do [ -d "/sys/class/net/$i" ] || [ "$DRY" = 1 ] || { echo "no such port: $i" >&2; exit 1; }; done
    run ip link add name "$BR" type bridge stp_state 0
    run ip link set "$WAN" down; run ip link set "$LAN" down
    run ip addr flush dev "$WAN"; run ip addr flush dev "$LAN"
    run ip link set "$WAN" master "$BR"; run ip link set "$LAN" master "$BR"
    run ip link set "$WAN" up; run ip link set "$LAN" up; run ip link set "$BR" up
    # no routing, no address toward the modem: the Box is invisible from outside
    run sysctl -qw net.ipv4.ip_forward=0 net.ipv6.conf.all.forwarding=0
    if [ -n "$IP" ]; then run ip addr add "$IP" dev "$BR"; fi
    if [ "$BRIDGE_RULES" = 1 ]; then
      run nft add table bridge "$TABLE"
      # packets for the board itself: only from the home port
      run nft "add chain bridge $TABLE input { type filter hook input priority 0; policy accept; }"
      run nft add rule bridge "$TABLE" input iifname "\"$WAN\"" counter drop
      # packets crossing the bridge: count only, never drop or change
      run nft "add chain bridge $TABLE forward { type filter hook forward priority 0; policy accept; }"
      run nft add rule bridge "$TABLE" forward iifname "\"$LAN\"" counter comment "\"out: home to modem\""
      run nft add rule bridge "$TABLE" forward iifname "\"$WAN\"" counter comment "\"in: modem to home\""
    fi
    echo "bridge $BR up ($LAN <-> $WAN), rules=$BRIDGE_RULES"
    ;;
  down)
    need_ports
    run nft delete table bridge "$TABLE" 2>/dev/null || true
    run ip link set "$WAN" nomaster 2>/dev/null || true
    run ip link set "$LAN" nomaster 2>/dev/null || true
    run ip link del "$BR" 2>/dev/null || true
    echo "bridge removed; ports left as plain interfaces"
    ;;
  status)
    ip -br link show "$BR" 2>/dev/null || echo "no bridge $BR"
    nft list table bridge "$TABLE" 2>/dev/null || echo "no rules table $TABLE"
    ;;
  *) echo "usage: $0 up|down|status --wan IFACE --lan IFACE [--ip CIDR] [--dry-run]" >&2; exit 2 ;;
esac
