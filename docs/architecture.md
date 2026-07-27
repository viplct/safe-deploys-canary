# Architecture walkthrough

This lab isolates the reliability lever with the best return per unit effort: not the
code, but **how the code reaches production.**

## 1. Humans are the #1 cause of outages

Post-incident data across the industry consistently finds operator actions — a bad
config push, a broken deploy — as the leading cause of outages, ahead of hardware and
even software bugs in the abstract. The lesson isn't "hire better people"; it's that
the *process* around shipping is where reliability is won or lost.

You will ship bad changes. The design goal is to make each one **cheap**: small
exposure, short duration, automatic reversal.

## 2. Big-bang: maximum blast radius

The big-bang model flips 100% of traffic to the new version at deploy. When the
release is broken, everyone is affected immediately, and it stays broken until a human
detects it and reacts — modelled here as a 30-tick manual MTTR. Result: 30,000 failed
requests and a 100% blast radius. The damage scales with how long a human takes to
notice, which is exactly the variable you don't want on the critical path.

## 3. Canary: contain, detect, revert

The canary model changes three things:

1. **Progressive exposure** — the new version gets 5% of traffic first, promoted in
   stages (5% -> 25% -> 50% -> 100%) only while healthy.
2. **Automated health check** — a monitor watches the canary's error rate every tick.
3. **Automatic rollback** — when the error rate stays over threshold for a few ticks,
   it reverts without waiting for a human.

Because the bad release only ever saw 5% of traffic and was pulled in 3 ticks, it
caused 150 failed requests instead of 30,000 — a 99.5% reduction. Same broken code;
the rollout strategy contained it.

## 4. The moving parts that make it work

- **A traffic-splitting mechanism** (load balancer weights, service mesh, feature
  flags) to route a slice to the new version.
- **A signal** — error rate, latency, saturation — compared *canary vs baseline*, not
  against a guessed absolute threshold, so normal variance doesn't cause false trips.
- **A fast, boring rollback** — reverting must be a button or automatic, never a
  hotfix authored under pressure.
- **Backward-compatible changes** — so rollback is always safe. A forward-only
  database migration can't be reverted; decouple schema changes from code (expand /
  contract) to keep rollback available.

## 5. What to take to an interview

- **How you deploy is a reliability decision**, and often the cheapest big win —
  operator/deploy error is the #1 outage cause.
- **Progressive delivery** shrinks blast radius; **automated rollback** shrinks
  time-to-recover. You want both.
- Think in **blast radius**: for any risky change, who sees it, for how long, and how
  do we undo it — before shipping, not during the incident.
- Keep changes **backward-compatible** so rollback is always an option.
