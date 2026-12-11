# N4S Box

Your data is N4S: **Not 4 Sale**. It is yours, and you decide whether to give it away.

N4S Box is a small, cheap device for the home network (an Orange Pi / NanoPi class board with two network ports). It records **which device sends data to which collector**: phones, apps, smart TVs, voice assistants, consoles, not only the browser. A "reverse Pi-hole": Pi-hole stops ads coming in; N4S Box makes visible, and optionally stops, data going out.

Status: **proposal, nothing built yet.**

## In short
- **Record only by default.** Nothing is blocked; every new collector goes into a ledger on the device, with the kinds of data it probably receives, their estimated value to the collector, and how to take them back.
- **Protection mode, one switch.** Consent per company for new collectors (Allow always / Only today / Deny), essential services always pass, a "Pause 10 minutes" valve, rules per category.
- **Never in the way.** Automatic fail-open (the Box becomes a plain cable if its software fails) and a mechanical A/B switch to bypass it in one move, even when it is switched off.
- **Never a weakness.** Invisible from the internet (it works as a bridge), dashboard only from the home network, no remote access by default, only kinds of data stored, never the values.
- **Honest about its limits.** Traffic is encrypted: the Box sees *to whom* data goes, not *what*. Kinds of data are shown as "deduced", distinct from what the N4S browser extension actually observes. Opening the traffic is optional, per device, and off by default.

## Part of the Klin family
N4S Box is a **spin-off of [Klin](https://github.com/ciao-madesign/klin)** and follows its principles and charter. The idea, the owner's decisions and the full proposal live in Klin:

| What | Where |
|---|---|
| N4S Box proposal (P46): decisions, protection mode, bypass, security, hardware, steps | [`klin/docs/proposals/n4s-box.md`](https://github.com/ciao-madesign/klin/blob/claude/inspiring-mccarthy-prcv1e/docs/proposals/n4s-box.md) |
| N4S browser extension proposal (P45) | [`klin/docs/proposals/n4s.md`](https://github.com/ciao-madesign/klin/blob/claude/inspiring-mccarthy-prcv1e/docs/proposals/n4s.md) |
| N4S browser extension (code, not started) | [`klin/extensions/n4s`](https://github.com/ciao-madesign/klin/tree/claude/inspiring-mccarthy-prcv1e/extensions/n4s) |
| Klin principles and charter | [`klin/docs/PRINCIPLES.md`](https://github.com/ciao-madesign/klin/blob/claude/inspiring-mccarthy-prcv1e/docs/PRINCIPLES.md), [`klin/docs/CHARTER.md`](https://github.com/ciao-madesign/klin/blob/claude/inspiring-mccarthy-prcv1e/docs/CHARTER.md) |

Klin's default branch is `claude/inspiring-mccarthy-prcv1e`; if it is renamed to `main`, GitHub redirects these links.

### Shared with N4S (Klin is the source)
- **Ledger format:** the same records as the N4S extension, so browser and Box merge into one ledger for the house.
- **Value table and methodology:** ranges, sources and reliability in Greenweb's format; never re-invented here.
- **Recipient cards and GDPR request templates.**

N4S Box pins a version of these shared parts. A change goes to Klin first, then is pinned here.

### Split of work
| | N4S extension (in Klin) | N4S Box (this repository) |
|---|---|---|
| Sees | what the browser sends | to whom every device sends |
| Runs on | the user's browser | a board in the home network |
| Code | `klin/extensions/n4s` | here |

## Steps (from the proposal)
0. Shared parts ready in Klin (value table, ledger format). *Status 11 Dec 2026:* value table has 20 values, all sourced (Duke, CNIL, OECD, Meta, BEUC, ECB rate, Winegar and Sunstein, noyb, Prince); no European per-record price in public sources; ledger format not started. See [`klin/extensions/n4s`](https://github.com/ciao-madesign/klin/tree/claude/inspiring-mccarthy-prcv1e/extensions/n4s).
1. Bench prototype: bridge, fail-open watchdog, measured speed, A/B switch.
2. Ledger, record only, and dashboard.
3. Recipient cards and taking back.
4. Protection mode.
5. Link with the N4S extension (local only, opt-in).
6. Opening the traffic (optional, per device), after its ADR.

## To decide here
- How notifications reach the phone without outside services.
- Default when the user does not answer in protection mode.
- Tracker and company lists, with their licences.
- Board model, measured speed and temperature.

## Licence
MIT, see [`LICENSE`](LICENSE), like the original code of Klin. Documentation: CC BY 4.0, as in Klin (to state in each documentation file when added).
