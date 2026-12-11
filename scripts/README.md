# Scripts (step 1, bench prototype)

Nothing here runs by itself and nothing is permanent: a reboot returns the board to normal. Every script needs `--wan` and `--lan` named explicitly where it touches the network, and the bridge and watchdog scripts have `--dry-run`.

| Script | What it does |
|---|---|
| `bridge/setup-bridge.sh up\|down\|status` | Joins the two ports into a bridge (`br-n4s`), counts traffic with nftables, answers only on the home port. `BRIDGE_RULES=0` for a plain bridge. |
| `watchdog/n4s-watchdog.sh` | Checks bridge, links, analysis process, temperature and load every 2 seconds. On any fault it removes the rules and keeps the plain bridge forwarding (fail-open). |
| `watchdog/n4s-watchdog.service` | systemd unit for the watchdog. |
| `bench/measure.sh` | Speed in both directions, delay, loss and board temperature; one line per test in `results/bench.csv`. |

Order and acceptance checks: [`../docs/step1-bench-plan.md`](../docs/step1-bench-plan.md).

Example, board with ports `eth0` (modem) and `eth1` (home):

```bash
sudo scripts/bridge/setup-bridge.sh up --wan eth0 --lan eth1 --ip 192.168.1.2/24 --dry-run
sudo scripts/bridge/setup-bridge.sh up --wan eth0 --lan eth1 --ip 192.168.1.2/24
sudo scripts/watchdog/n4s-watchdog.sh --wan eth0 --lan eth1
```

## Ledger (step 2)

See `docs/step2-ledger-plan.md`. Quick try:

    python3 -I box/ledger/ledger.py ingest --db /tmp/n4s.db --events events.jsonl
    python3 -I box/ledger/ledger.py report --db /tmp/n4s.db
