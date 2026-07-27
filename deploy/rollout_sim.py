"""Safe deploys: the same broken release shipped two ways.

Operator error and bad config/deploys are the #1 cause of outages — far ahead of
hardware. You can't stop humans shipping bad changes, so you make bad changes
*cheap*: expose them to a sliver of traffic, watch, and roll back automatically.

This simulation ships a release that fails 100% of the requests it serves, and
compares:

  BIG-BANG  — flip 100% of traffic to the new version at once. It stays broken until
              a HUMAN notices and rolls back (slow).
  CANARY    — send a small % first, with an automated health check that rolls back
              within a few ticks if error rate spikes. Most users never see it.

Each tick is a unit of time (think "one minute"). Traffic is steady.

Run:  python deploy/rollout_sim.py   (or: make run)
"""

from __future__ import annotations

TICKS = 60
DEPLOY_AT = 10
TRAFFIC = 1000            # requests per tick
ERR_BAD = 1.0            # the new release fails everything it serves

# Big-bang: no automation, a human notices and rolls back after this long.
HUMAN_MTTR = 30          # ticks (e.g. ~30 minutes to detect + react by hand)

# Canary: staged exposure, plus an automated monitor.
CANARY_STAGES = [0.05, 0.25, 0.50, 1.00]  # % of traffic per stage if healthy
STAGE_INTERVAL = 10                        # ticks between stage promotions
ERR_THRESHOLD = 0.05                       # auto-rollback if error rate exceeds this
DETECT_TICKS = 3                           # sustained ticks over threshold -> rollback


def simulate_big_bang() -> list[float]:
    """100% exposure from deploy until a human rolls back."""
    failed = []
    for t in range(TICKS):
        live = DEPLOY_AT <= t < DEPLOY_AT + HUMAN_MTTR
        frac = 1.0 if live else 0.0
        failed.append(TRAFFIC * frac * ERR_BAD)
    return failed


def simulate_canary() -> tuple[list[float], list[float]]:
    """Staged exposure with an automated health check + rollback.
    Returns (failed_per_tick, exposure_fraction_per_tick)."""
    failed, exposure = [], []
    deployed = rolled_back = False
    stage = 0
    ticks_in_stage = bad_ticks = 0
    frac = 0.0

    for t in range(TICKS):
        if t >= DEPLOY_AT and not deployed and not rolled_back:
            deployed, stage, frac, ticks_in_stage = True, 0, CANARY_STAGES[0], 0

        # This tick's damage at the current exposure.
        failed.append(TRAFFIC * frac * ERR_BAD)
        exposure.append(frac)

        if deployed and not rolled_back:
            observed_err = ERR_BAD if frac > 0 else 0.0
            if observed_err > ERR_THRESHOLD:
                bad_ticks += 1
                if bad_ticks >= DETECT_TICKS:      # monitor trips -> auto-rollback
                    rolled_back, frac = True, 0.0
            else:
                bad_ticks = 0
                ticks_in_stage += 1
                if ticks_in_stage >= STAGE_INTERVAL and stage < len(CANARY_STAGES) - 1:
                    stage += 1
                    frac = CANARY_STAGES[stage]
                    ticks_in_stage = 0

    return failed, exposure


def sparkline(fracs: list[float], width: int = 60) -> str:
    blocks = " ▁▂▃▄▅▆▇█"
    step = len(fracs) / width
    out = []
    for i in range(width):
        v = fracs[int(i * step)]
        # Any nonzero exposure shows at least one block, so 5% is still visible.
        idx = 0 if v <= 0 else max(1, round(v * (len(blocks) - 1)))
        out.append(blocks[idx])
    return "".join(out)


def recover_ticks(failed: list[float]) -> int:
    live = [i for i, f in enumerate(failed) if f > 0]
    return (live[-1] - live[0] + 1) if live else 0


def main() -> None:
    bb = simulate_big_bang()
    cn, exposure = simulate_canary()

    bb_failed, cn_failed = sum(bb), sum(cn)
    bb_peak = max(bb) / TRAFFIC * 100
    cn_peak = max(exposure) * 100

    print(f"Shipping a release that fails 100% of what it serves. "
          f"Traffic {TRAFFIC}/tick.\n")

    print(f"Exposure to the bad release over time (bar height = % of traffic):\n")
    print(f"  big-bang   {sparkline([f / TRAFFIC for f in bb])}")
    print(f"  canary     {sparkline(exposure)}")
    deploy_col = int(DEPLOY_AT / TICKS * 60)
    print(f"             {' ' * deploy_col}^deploy\n")

    print(f"  {'metric':<26}{'big-bang':>12}{'canary':>12}")
    print(f"  {'-'*50}")
    print(f"  {'peak blast radius':<26}{bb_peak:>11.0f}%{cn_peak:>11.0f}%")
    print(f"  {'time broken (ticks)':<26}{recover_ticks(bb):>12}{recover_ticks(cn):>12}")
    print(f"  {'total failed requests':<26}{bb_failed:>12,.0f}{cn_failed:>12,.0f}")

    reduction = (1 - cn_failed / bb_failed) * 100 if bb_failed else 0
    print(f"\nCanary caught the same bad deploy with a {cn_peak:.0f}% blast radius and")
    print(f"auto-rolled-back in {recover_ticks(cn)} ticks, cutting failed requests by "
          f"{reduction:.1f}%")
    print(f"({bb_failed:,.0f} -> {cn_failed:,.0f}). The change was just as broken —")
    print("the rollout strategy is what contained the damage.")


if __name__ == "__main__":
    main()
