# Hardware and budget

*Note of 11 Dec 2026. Prices are indicative, not quotes; shipping not included.*

## Choice for the bench: NanoPi R3S (1 GB)

- FriendlyElec NanoPi R3S LTS, Rockchip RK3566 (4 cores), 1 or 2 GB RAM, **two gigabit Ethernet ports**, microSD slot, Debian and OpenWrt supported. About 40 € for the board.
- The 1 GB version without eMMC is enough for the bench: in step 1 the kernel does the bridging and the software only watches. More memory matters later (classification, SQLite, dashboard).
- **Do not use a generic board with USB-Ethernet adapters.** The Box needs two real gigabit ports.
- Speed at 1 Gbit/s is **not assumed**: it is measured in step 1 (`scripts/bench/measure.sh`).

## Full kit (first prototype)

| Part | Spec | Estimate |
|---|---|---|
| Board | NanoPi R3S LTS 1 GB | 40 € |
| Storage | microSD 16 GB A1 | 4 € |
| Power | USB-C 5 V 2 A | 5 € |
| Case | R3S compatible | 5 € |
| Bypass | mechanical Ethernet A/B switch, truly bidirectional, gigabit (not an RJ45 splitter) | 18 € |
| Cables | 3 × Cat5e | 4 € |
| **Total** | | **76 €** |

## Three budgets

| Budget | Goal |
|---|---|
| 40 € | Electronic bench prototype, with recovered power supply, card and cables; case 3D-printed |
| 60–80 € | Complete prototype with the A/B bypass |
| 90–110 € | A more finished first unit: power, case and protection |

## What the 40 € bench can and cannot check

Can: bridge works, traffic passes, nftables counters, watchdog and software fail-open, speed, temperature, power use.

Cannot: the A/B bypass. Without the switch, "bypass" means plugging the router straight into the home network by hand while the board is off. It is **not** the mechanical bypass of the project and not a final solution. **The Box is never installed in a real home without the A/B switch.**

## Recommendation

Do not drop the two Ethernet ports to fit the budget. Start from the R3S, buy the A/B switch before any real-home use: minimum realistic budget about **75 €**.
