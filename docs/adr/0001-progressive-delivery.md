# ADR-0001 — Progressive delivery by default

**Status:** Accepted · **Context:** how changes reach production

## Context

Operator actions — bad config, bad deploys — are the leading cause of outages. A
big-bang deploy exposes 100% of users to a bad change the instant it ships; the
simulation shows that costing 30,000 failed requests at a 100% blast radius. The
problem isn't that bad changes happen (they always will) — it's that big-bang makes
every one of them maximally expensive.

## Decision

Roll out risky changes **progressively**: expose a small percentage of traffic first
(a canary), then promote through stages (e.g. 5% -> 25% -> 50% -> 100%) only while
health signals stay green. Route with load-balancer weights, a service mesh, or
feature flags.

## Rationale

- Blast radius scales with exposure. A canary caps the users a bad change can hurt
  to the canary percentage — 5% instead of 100% in the sim (150 vs 30,000 failed
  requests).
- Many classes of bug (crashes, error spikes, latency regressions) manifest quickly
  at low traffic, so a small canary detects them before wide exposure.
- Staged promotion gives a natural gate to halt and revert at each step.

## Consequences

**Positive**

- Bad changes hurt few users for a short time instead of everyone at once.
- Deploys become routine and low-drama, which encourages small, frequent changes —
  themselves safer than big batches.

**Negative / trade-offs**

- Requires traffic-splitting infrastructure and running two versions simultaneously,
  which constrains changes to be **backward-compatible** (especially at the data
  layer).
- Some bugs only surface at full scale or over time (cache effects, data migrations,
  rare code paths); canary shrinks blast radius but is not a universal detector.

## Notes

Pair progressive delivery with automated rollback — exposure control without fast
reversal only limits *who* is hurt, not *how long*. See
[ADR-0002](0002-automated-rollback.md).
