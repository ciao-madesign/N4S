# Step 1: bench prototype

Goal: prove on a real board that the Box can sit between the modem and the home network **without ever getting in the way**. No ledger, no analysis, no dashboard yet.

Decisions this step must confirm (from the Klin proposal P46): full mode (two-port bridge in the traffic path), record only by default, immediate bypass when something fails, never a weakness for the network.

## What to build

| Part | File | Done when |
|---|---|---|
| Bridge between two ports | `scripts/bridge/setup-bridge.sh` | traffic passes both ways; undo script restores the board |
| Network rules, counters only | same script (nft table `n4s`) | counters grow, nothing is dropped or changed |
| Management only from the home side | same script | the board's address answers on the home port, not on the modem port |
| Watchdog with fail-open | `scripts/watchdog/n4s-watchdog.sh` | killing the analysis, filling the CPU or stopping the rules never stops traffic |
| Measurements | `scripts/bench/measure.sh` | speed, delay and temperature saved in a file per test |
| Mechanical bypass | A/B switch, bought and tested by hand | with the Box unplugged, the home network still works in under one minute |

## Hardware for the bench

- One candidate board with two network ports (NanoPi R3S, R4S or Orange Pi R1 Plus LTS; see the proposal). Start with the cheapest that has two ports.
- A modem or router, a second computer on the home side, a third on the "internet" side for `iperf3`. A laptop and a USB network adapter are enough for a first test.
- One A/B switch (the proposal suggests 15 to 25 EUR), to be tested last.
- Note the exact board, system image and kernel in the first results file.

## Order of work

1. **Baseline.** Measure the network without the Box (`measure.sh baseline`).
2. **Plain bridge.** Run `setup-bridge.sh up`, no rules (`BRIDGE_RULES=0`), measure again.
3. **Bridge with counters.** Same with rules on (`BRIDGE_RULES=1`), measure again. Compare: the goal is a loss of speed below 5% and an added delay below 1 ms on the board you pick (targets to confirm, not promises).
4. **Watchdog.** Install it, then break things on purpose (see the checklist below) and check traffic keeps flowing.
5. **Heat.** Run `measure.sh soak` for at least one hour at full speed. Note temperature and any throttling.
6. **Power and reboot.** Pull the power, plug it back, time how long the network is down. Then test the A/B switch.
7. **Write the results** in `docs/bench-results.md` (one table per board) and open the decision records (ADR) the results call for.

## Fail-open checklist (do each one, tick it in the results)

- [ ] Kill the analysis process: traffic keeps flowing, watchdog logs it.
- [ ] Delete the `n4s` rules by hand: traffic keeps flowing.
- [ ] Load the CPU to 100% for 5 minutes: traffic keeps flowing.
- [ ] Unplug the home-side cable and plug it back: bridge recovers alone.
- [ ] Reboot the board: note the downtime and that rules come back only after the watchdog says healthy.
- [ ] Pull the power: A/B switch restores the connection.
- [ ] From the modem side, try to reach the board's address and its ports: nothing answers.

## Rules the scripts follow

- Nothing runs on its own. Every script needs root, names the two ports explicitly, and has a `--dry-run` that prints what it would do.
- Changes are runtime only (lost at reboot) during the bench. Making it permanent is a later step, after the results.
- "Fail-open" means: remove our rules and keep the plain bridge forwarding. The Box never drops traffic because of its own fault.
- If the bridge itself is down the Box cannot help: that case is covered only by the mechanical switch, which is why it is tested.
- The board's address answers on the home port only. No remote access, no open port toward the modem.

## Not in this step

Ledger, deduction of kinds of data, dashboard, protection mode, opening encrypted traffic, the browser extension link. Anything about the browser extension belongs to the Klin repository (`extensions/n4s`).
