#!/usr/bin/env python3
"""
AI Data Center Per-MW Unit Economics — 10-Year Model v2

Upgrades over v1:
- 10-year horizon (vs 5-year)
- Per-year price changes (Y1-Y10 individually configurable)
- Optional GPU mid-cycle refresh (e.g., Y6 Vera Rubin upgrade)
- DC shell residual at Y10 (separate from GPU residual)
- Optional leverage layer (debt + interest)
- Optional after-tax layer (with depreciation tax shield)
- Optional Monte Carlo sensitivity (price + util + capex distributions)

Usage:
    python dc_irr_model_v2.py                # run all preset scenarios
    python dc_irr_model_v2.py --montecarlo   # add Monte Carlo on Base case
"""

import argparse
import random
from dataclasses import dataclass, field
from typing import List


# ============================================================
# Math primitives
# ============================================================
def npv(rate: float, cashflows: List[float]) -> float:
    return sum(cf / (1 + rate) ** t for t, cf in enumerate(cashflows))


def irr(cashflows: List[float]) -> float:
    """Bisection IRR; range [-99%, 500%]."""
    lo, hi = -0.99, 5.0
    for _ in range(200):
        mid = (lo + hi) / 2
        v = npv(mid, cashflows)
        if abs(v) < 1e-6:
            return mid
        if v > 0:
            lo = mid
        else:
            hi = mid
    return mid


def payback(cashflows: List[float]) -> float:
    cum = 0.0
    for t, cf in enumerate(cashflows):
        prev = cum
        cum += cf
        if cum >= 0 and prev < 0:
            return t - 1 + (-prev / cf)
    return float("inf")


# ============================================================
# Scenario dataclass
# ============================================================
@dataclass
class Scenario:
    """All inputs for a single per-MW scenario, 10-year horizon."""

    name: str

    # Capex (US$M / MW)
    gpu_capex: float = 30.0
    other_it: float = 10.0
    dc_capex: float = 19.0

    # Revenue & Operations
    y1_revenue: float = 15.0  # Y1 IaaS revenue per MW
    managed_premium: float = 0.0  # 0.0 = pure IaaS; 1.0 = +100% (Crusoe slide bull)
    utilization: float = 1.0
    annual_opex: float = 1.1

    # Per-year price changes (% YoY change vs prior year). Y1 is offset from y1_revenue base.
    # Length must be 10. Example default: flat path.
    year_decays: List[float] = field(default_factory=lambda: [0.0] * 10)

    # GPU mid-cycle refresh
    refresh_year: int = 0  # 0 = no refresh; 5-7 = Vera Rubin etc.
    refresh_capex_pct: float = 1.0  # multiplier on original GPU capex
    refresh_revenue_boost: float = 0.5  # +50% revenue lift in refresh year

    # Residual values (Y10)
    gpu_residual_pct: float = 0.05  # 5% of original GPU capex
    dc_residual_pct: float = 0.40  # 40% of DC capex

    # Financial parameters
    discount_rate: float = 0.10
    tax_rate: float = 0.21  # for after-tax calc
    debt_pct: float = 0.0  # leverage; 0.0 = unlevered
    debt_rate: float = 0.085  # SOFR+300 ~= 8.5%

    @property
    def total_initial_capex(self) -> float:
        return self.gpu_capex + self.other_it + self.dc_capex

    @property
    def refresh_capex(self) -> float:
        return self.gpu_capex * self.refresh_capex_pct if self.refresh_year > 0 else 0.0

    def revenue_path(self) -> List[float]:
        """Effective revenue per year (after util, managed, decays, refresh boost)."""
        path = []
        # Y1 starts from y1_revenue × (1 + Y1_decay)
        curr = self.y1_revenue * (1 + self.year_decays[0] / 100)
        for t in range(10):
            yr = t + 1
            # Apply refresh boost in the refresh year (before decay)
            if yr == self.refresh_year and self.refresh_year > 0:
                curr = curr * (1 + self.refresh_revenue_boost)
            # Apply decay for Y2-Y10
            if yr > 1:
                curr = curr * (1 + self.year_decays[t] / 100)
            path.append(curr * self.utilization * (1 + self.managed_premium))
        return path

    def annual_dep(self) -> float:
        """Straight-line annual D&A. GPU 5yr to salvage, IT 5yr to 0, DC 15yr to salvage."""
        gpu_dep = self.gpu_capex * (1 - self.gpu_residual_pct) / 5
        other_dep = self.other_it / 5
        dc_dep = self.dc_capex * (1 - self.dc_residual_pct) / 15
        # Refresh GPU also depreciates over remaining life
        if self.refresh_year > 0:
            remaining = max(1, 10 - self.refresh_year)
            gpu_dep += self.refresh_capex * (1 - self.gpu_residual_pct) / remaining
        return gpu_dep + other_dep + dc_dep

    def cash_flows_unlevered(self) -> List[float]:
        """Y0=-capex; Y1-Y10 = rev - opex (- refresh) (+ residual at Y10)."""
        rev = self.revenue_path()
        op = self.annual_opex * (1 + self.managed_premium * 0.3)
        cf = [-self.total_initial_capex]
        for t in range(10):
            yr = t + 1
            net = rev[t] - op
            if yr == self.refresh_year:
                net -= self.refresh_capex
            if yr == 10:
                net += self.gpu_capex * self.gpu_residual_pct
                net += self.dc_capex * self.dc_residual_pct
                if self.refresh_year > 0:
                    net += self.refresh_capex * self.gpu_residual_pct
            cf.append(net)
        return cf

    def cash_flows_after_tax(self) -> List[float]:
        rev = self.revenue_path()
        op = self.annual_opex * (1 + self.managed_premium * 0.3)
        dep = self.annual_dep()
        cf = [-self.total_initial_capex]
        for t in range(10):
            yr = t + 1
            ebit = rev[t] - op - dep
            tax = max(0, ebit) * self.tax_rate
            net = rev[t] - op - tax  # add back D&A (non-cash)
            if yr == self.refresh_year:
                net -= self.refresh_capex
            if yr == 10:
                net += self.gpu_capex * self.gpu_residual_pct
                net += self.dc_capex * self.dc_residual_pct
                if self.refresh_year > 0:
                    net += self.refresh_capex * self.gpu_residual_pct
            cf.append(net)
        return cf

    def cash_flows_equity(self) -> List[float]:
        """Levered equity CF. Debt is sized as % of initial capex; interest-only with bullet repayment."""
        debt = self.total_initial_capex * self.debt_pct
        equity_in = self.total_initial_capex - debt
        rev = self.revenue_path()
        op = self.annual_opex * (1 + self.managed_premium * 0.3)
        dep = self.annual_dep()
        interest = debt * self.debt_rate

        cf = [-equity_in]
        for t in range(10):
            yr = t + 1
            ebit = rev[t] - op - dep
            ebt = ebit - interest
            tax = max(0, ebt) * self.tax_rate
            ni = ebt - tax
            eq_cf = ni + dep  # add back non-cash dep
            if yr == self.refresh_year:
                eq_cf -= self.refresh_capex
            if yr == 10:
                eq_cf += self.gpu_capex * self.gpu_residual_pct
                eq_cf += self.dc_capex * self.dc_residual_pct
                if self.refresh_year > 0:
                    eq_cf += self.refresh_capex * self.gpu_residual_pct
                eq_cf -= debt  # bullet repayment
            cf.append(eq_cf)
        return cf

    def report(self):
        print(f"\n{'=' * 80}")
        print(f"  {self.name}")
        print(f"{'=' * 80}")

        rev = self.revenue_path()
        cf_u = self.cash_flows_unlevered()
        cf_at = self.cash_flows_after_tax()

        print(
            f"\n{'Year':<6}{'Rev':>8}{'Opex':>8}{'Refresh':>10}{'Resid':>10}{'Net CF':>10}{'Cum':>10}"
        )
        print("-" * 62)
        op = self.annual_opex * (1 + self.managed_premium * 0.3)
        cum = cf_u[0]
        print(f"{'Y0':<6}{'':>8}{'':>8}{'':>10}{'':>10}{cf_u[0]:>10,.2f}{cum:>10,.2f}")
        for t in range(10):
            yr = t + 1
            r = rev[t]
            refcx = self.refresh_capex if yr == self.refresh_year else 0
            resid = 0
            if yr == 10:
                resid = (
                    self.gpu_capex * self.gpu_residual_pct
                    + self.dc_capex * self.dc_residual_pct
                )
                if self.refresh_year > 0:
                    resid += self.refresh_capex * self.gpu_residual_pct
            net = cf_u[yr]
            cum += net
            refcx_s = f"-{refcx:.1f}" if refcx > 0 else "—"
            resid_s = f"{resid:.1f}" if resid > 0 else "—"
            print(
                f"{'Y' + str(yr):<6}{r:>8,.2f}{op:>8,.2f}{refcx_s:>10}{resid_s:>10}{net:>10,.2f}{cum:>10,.2f}"
            )

        print("\n--- UNLEVERED PRE-TAX ---")
        for r in [0.06, 0.10, 0.15]:
            print(f"  NPV @ {r:.0%}: ${npv(r, cf_u):>+8,.2f}M")
        irr_u = irr(cf_u)
        print(f"  10Y IRR:    {irr_u:.2%}")
        print(f"  Payback:    {payback(cf_u):.2f} yr")
        print(f"  MOIC:       {sum(cf_u[1:]) / abs(cf_u[0]):.2f}x")

        print(f"\n--- AFTER-TAX (rate={self.tax_rate:.0%}) ---")
        irr_at = irr(cf_at)
        print(f"  IRR (AT):   {irr_at:.2%}")
        print(f"  NPV @ 10%:  ${npv(0.10, cf_at):>+8,.2f}M")
        print(f"  Annual D&A: ${self.annual_dep():.2f}M")

        if self.debt_pct > 0:
            cf_eq = self.cash_flows_equity()
            irr_eq = irr(cf_eq)
            print(
                f"\n--- LEVERED EQUITY ({self.debt_pct:.0%} debt @ {self.debt_rate:.1%}) ---"
            )
            print(f"  Equity in:  ${abs(cf_eq[0]):.2f}M")
            print(f"  Equity IRR: {irr_eq:.2%}")
            print(f"  Eq MOIC:    {sum(cf_eq[1:]) / abs(cf_eq[0]):.2f}x")


# ============================================================
# Preset scenarios
# ============================================================
SCENARIOS = {
    "Bull-IaaS (Crusoe slide literal)": Scenario(
        name="Bull-IaaS (Crusoe slide literal)",
        gpu_capex=30,
        other_it=10,
        dc_capex=19,
        y1_revenue=15,
        managed_premium=0,
        utilization=1.0,
        annual_opex=1.1,
        year_decays=[0] * 10,
        refresh_year=0,
        gpu_residual_pct=0.20,
        dc_residual_pct=0.30,
    ),
    "Bull-Managed (100% premium)": Scenario(
        name="Bull-Managed (100% premium)",
        gpu_capex=30,
        other_it=10,
        dc_capex=19,
        y1_revenue=15,
        managed_premium=1.0,
        utilization=1.0,
        annual_opex=1.1,
        year_decays=[0] * 10,
        refresh_year=0,
        gpu_residual_pct=0.20,
        dc_residual_pct=0.30,
    ),
    "Base (4-AI consensus, GB300, no refresh)": Scenario(
        name="Base (4-AI consensus, GB300, no refresh)",
        gpu_capex=30,
        other_it=12,
        dc_capex=22,
        y1_revenue=14,
        managed_premium=0.25,
        utilization=0.80,
        annual_opex=2.5,
        year_decays=[0, 0, -5, -15, -20, -15, -10, -10, -5, -5],
        refresh_year=0,
        gpu_residual_pct=0.08,
        dc_residual_pct=0.50,
    ),
    "Vera Rubin Shock + Y6 Refresh": Scenario(
        name="Vera Rubin Shock + Y6 Refresh",
        gpu_capex=30,
        other_it=12,
        dc_capex=22,
        y1_revenue=14,
        managed_premium=0.25,
        utilization=0.80,
        annual_opex=2.5,
        year_decays=[0, 0, -10, -30, -40, -20, 0, -10, -15, -20],
        refresh_year=6,
        refresh_capex_pct=0.80,
        refresh_revenue_boost=0.60,
        gpu_residual_pct=0.08,
        dc_residual_pct=0.50,
    ),
    "Bear (CRWV-style, mixed fleet, asset-light)": Scenario(
        name="Bear (CRWV-style, mixed fleet, asset-light)",
        gpu_capex=20,
        other_it=7,
        dc_capex=0,
        y1_revenue=8.4,
        managed_premium=0,
        utilization=0.80,
        annual_opex=4.5,
        year_decays=[10, 5, -10, -25, -30, -25, -15, -10, -5, 0],
        refresh_year=0,
        gpu_residual_pct=0.05,
        dc_residual_pct=0.0,
    ),
    "Levered Bull-IaaS (65% debt)": Scenario(
        name="Levered Bull-IaaS (65% debt)",
        gpu_capex=30,
        other_it=10,
        dc_capex=19,
        y1_revenue=15,
        managed_premium=0,
        utilization=1.0,
        annual_opex=1.1,
        year_decays=[0] * 10,
        refresh_year=0,
        gpu_residual_pct=0.20,
        dc_residual_pct=0.30,
        debt_pct=0.65,
        debt_rate=0.085,
    ),
}


# ============================================================
# Monte Carlo
# ============================================================
def monte_carlo(base: Scenario, n_runs: int = 1000):
    """Sample (revenue, capex, utilization, residual) jointly and compute IRR distribution."""
    irrs = []
    random.seed(42)
    for _ in range(n_runs):
        s = Scenario(
            name="MC-sample",
            gpu_capex=base.gpu_capex * random.gauss(1.0, 0.10),
            other_it=base.other_it,
            dc_capex=base.dc_capex,
            y1_revenue=base.y1_revenue * random.gauss(1.0, 0.20),  # σ=20% revenue
            managed_premium=base.managed_premium,
            utilization=max(0.5, min(1.0, base.utilization * random.gauss(1.0, 0.10))),
            annual_opex=base.annual_opex * random.gauss(1.0, 0.15),
            year_decays=[
                d + random.gauss(0, 5) for d in base.year_decays
            ],  # ±5pp noise per year
            refresh_year=base.refresh_year,
            refresh_capex_pct=base.refresh_capex_pct,
            refresh_revenue_boost=base.refresh_revenue_boost,
            gpu_residual_pct=max(0, base.gpu_residual_pct + random.gauss(0, 0.05)),
            dc_residual_pct=base.dc_residual_pct,
        )
        irrs.append(irr(s.cash_flows_unlevered()))
    irrs.sort()
    print(f"\n--- MONTE CARLO ({n_runs} runs) on '{base.name}' ---")
    print(f"  P10:    {irrs[int(n_runs * 0.10)]:.2%}")
    print(f"  P25:    {irrs[int(n_runs * 0.25)]:.2%}")
    print(f"  P50:    {irrs[int(n_runs * 0.50)]:.2%}")
    print(f"  P75:    {irrs[int(n_runs * 0.75)]:.2%}")
    print(f"  P90:    {irrs[int(n_runs * 0.90)]:.2%}")
    print(f"  Mean:   {sum(irrs) / n_runs:.2%}")
    pos = sum(1 for i in irrs if i > 0)
    print(f"  P(IRR > 0): {pos / n_runs:.1%}")
    above10 = sum(1 for i in irrs if i > 0.10)
    print(f"  P(IRR > 10%): {above10 / n_runs:.1%}")


# ============================================================
# Main
# ============================================================
def main():
    parser = argparse.ArgumentParser(
        description="AI Data Center Per-MW Unit Economics — 10Y Model v2"
    )
    parser.add_argument(
        "--montecarlo", action="store_true", help="Run Monte Carlo on Base scenario"
    )
    parser.add_argument(
        "--mc-runs", type=int, default=1000, help="Monte Carlo runs (default 1000)"
    )
    parser.add_argument("--scenario", type=str, help="Run only the named scenario")
    args = parser.parse_args()

    print("\n" + "#" * 80)
    print("# AI DATA CENTER PER-MW UNIT ECONOMICS — 10-YEAR MODEL v2")
    print("# All values in US$M per MW IT load. 10-year project horizon.")
    print("#" * 80)

    if args.scenario:
        if args.scenario in SCENARIOS:
            SCENARIOS[args.scenario].report()
        else:
            print(f"Unknown scenario. Available: {list(SCENARIOS.keys())}")
        return

    for s in SCENARIOS.values():
        s.report()

    # Summary
    print(
        f"\n\n{'=' * 90}\nSUMMARY (10Y unlevered pre-tax IRR + after-tax + levered where applicable)"
    )
    print("=" * 90)
    print(f"{'Scenario':<48}{'Unlev IRR':>12}{'After-tax':>12}{'Eq IRR':>12}")
    print("-" * 90)
    for s in SCENARIOS.values():
        irr_u = irr(s.cash_flows_unlevered())
        irr_at = irr(s.cash_flows_after_tax())
        irr_eq = irr(s.cash_flows_equity()) if s.debt_pct > 0 else float("nan")
        eq_str = f"{irr_eq:.2%}" if s.debt_pct > 0 else "n/a"
        print(f"{s.name:<48}{irr_u:>11.2%} {irr_at:>11.2%} {eq_str:>12}")

    if args.montecarlo:
        monte_carlo(
            SCENARIOS["Base (4-AI consensus, GB300, no refresh)"], n_runs=args.mc_runs
        )


if __name__ == "__main__":
    main()
