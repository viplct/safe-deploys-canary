# ADR-0002 — Automate the rollback, not just the deploy

**Status:** Accepted · **Context:** shrinking time-to-recover after a bad change

## Context

Progressive delivery ([ADR-0001](0001-progressive-delivery.md)) limits *who* a bad
change hurts. But damage also scales with *how long* it lasts, and a human in the
loop is slow: the simulation's manual rollback runs 30 ticks, versus 3 ticks when a
monitor reverts automatically. Time-to-recover is a variable you don't want depending
on someone noticing a dashboard.

## Decision

Automate rollback on a health signal. A monitor compares the canary against the
baseline (error rate, latency, saturation); if it degrades past a guardrail for a
short sustained window, the system **reverts automatically** — no human required to
detect or trigger it. Humans are notified, not on the critical path.

## Rationale

- Recovery time is dominated by *detection*, and machines detect and react faster and
  more consistently than a human watching graphs — 3 ticks vs 30 in the sim, a 10x
  reduction in exposure duration.
- An automated, frequently-exercised rollback path is a rollback you can trust. A
  manual "we'll roll back if needed" is untested until the worst moment.
- It removes pressure-authored hotfixes, which are themselves a common source of the
  *next* incident.

## Consequences

**Positive**

- Bad changes are reverted in seconds/minutes, cutting failed requests dramatically
  (99.5% in the sim).
- Rollback becomes boring and routine, so it actually works when it matters.

**Negative / trade-offs**

- Needs a **trustworthy signal**: compare canary vs baseline, over a sustained window,
  to avoid flapping on normal variance. A jumpy auto-rollback erodes trust.
- Rollback must be *safe*: forward-only database migrations can't simply be reverted.
  This forces backward-compatible, decoupled changes (expand/contract) — a discipline,
  not a free lunch.

## Notes

Automated rollback assumes the change is reversible. When it isn't (irreversible
migration, data backfill), the mitigation is to make it reversible first, not to skip
the canary.
