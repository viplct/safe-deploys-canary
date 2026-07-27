# Safe Deploys: Canary + Auto-Rollback

A runnable simulation of the single highest-leverage reliability practice most teams
under-invest in: **how you ship changes.** It ships the same broken release two
ways — all at once, and as a canary with automated rollback — and measures the blast
radius of each.

Pure standard library — no services, no dependencies, nothing to install.

> Part of my [Solution Architect labs](https://longpham.tech). Companion write-up: [The Cheapest Reliability Win: How You Deploy](https://longpham.tech/blog/safe-deploys-canary).

---

## Why this matters (the Solution Architect angle)

Study after study puts **operator actions — bad config and bad deploys — as the #1
cause of outages**, well ahead of hardware. That's oddly good news: you can't stop
disks from dying, but you *can* change how you ship. The goal isn't to never ship a
bad change (you will); it's to make a bad change **cheap** — seen by few users, for a
short time, and reverted automatically.

## Quick start

Requires only Python 3.10+.

```bash
make run
```

## What it shows

The same release — one that fails 100% of the requests it serves — shipped two ways
against steady traffic of 1000 req/tick (think one tick ≈ one minute):

```
Exposure to the bad release over time (bar height = % of traffic):

  big-bang             ██████████████████████████████
  canary               ▁▁▁
                       ^deploy
```

```
metric                        big-bang      canary
--------------------------------------------------
peak blast radius                 100%          5%
time broken (ticks)                 30           3
total failed requests           30,000         150
```

- **big-bang** — 100% of traffic flips to the new version at deploy. It stays broken
  for **30 ticks** until a human notices and rolls back by hand: **30,000 failed
  requests**, everyone affected.
- **canary** — 5% of traffic goes first. An automated health check sees the error
  rate spike and **rolls back in 3 ticks**, before promotion: **150 failed requests**,
  a 5% blast radius.

The release was *equally broken* in both runs. Canary cut failed requests by
**99.5%** — the rollout strategy, not the code, is what contained the damage.

## The practices this models

| Practice | What it buys |
|----------|--------------|
| **Progressive delivery** (canary / % rollout) | Bad changes reach few users, not all of them |
| **Automated health checks + rollback** | Machines revert in seconds/minutes, not the tens of minutes a human takes |
| **Fast, boring rollback** | Recovery is a button (or automatic), not a hotfix under pressure |
| **Blast-radius thinking** | Every risky change is scoped: who sees it, for how long, how do we undo it |

## What's inside

```
deploy/rollout_sim.py   The simulation: big-bang vs canary + auto-rollback
docs/architecture.md    Walkthrough
docs/adr/               Decision records
```

## Design decisions

- [ADR-0001 — Progressive delivery by default](docs/adr/0001-progressive-delivery.md)
- [ADR-0002 — Automate the rollback, not just the deploy](docs/adr/0002-automated-rollback.md)

## Honest caveats

- This is a stylized model: real error rates are noisy, canary analysis compares
  canary-vs-baseline (not a fixed threshold), and some bugs only appear at 100% (data
  migrations, cache effects). Canary shrinks blast radius; it doesn't make every bad
  deploy detectable at 5%.
- Numbers depend on the human-MTTR and detection settings at the top of the sim — all
  tunable. The **shape** (canary contains the blast radius, big-bang doesn't) is the
  durable result.
- Rollback isn't always trivial: a forward-only database migration can't just be
  reverted. That's an argument for backward-compatible changes, not against canaries.

## License

MIT — it's a learning lab, take anything useful.
