#!/usr/bin/env python3
"""
CRWV (CoreWeave) Valuation Model
Built on per-MW unit economics + financial engineering layer.

Inputs from CRWV FY2025 10-K (filed 2026-03-02):
- Revenue $5.131B, Cost of Revenue $1.453B (28%), Gross Margin 72%
- Active MW: 850 EOY 2025; Contracted: 3,100 MW (3.1 GW)
- Tech equipment: $20.9B; Total PP&E: $33.9B (incl $9.4B CIP)
- RPO: $60.7B / 5yr WAvg = $12.1B/yr forward annualized
- Deferred revenue: $8.2B (customer prepay)
- DDTL facilities: $13B+ (DDTL 1.0 $2.3B + 2.0 $7.6B + 2.1 $3.0B + 3.0)
- Customer A (Microsoft) = 68% A/R
- GPU useful life: 6 years (changed from 5 in 2023)
"""


def fmt(x, prefix="$", unit="B"):
    return f"{prefix}{x:,.1f}{unit}"


# =============================================================================
# FY2025 ACTUALS (from 10-K)
# =============================================================================
print("=" * 80)
print("CRWV FY2025 ACTUAL (from 10-K)")
print("=" * 80)
fy25 = {
    "revenue": 5.131,
    "cost_of_revenue": 1.453,
    "active_mw_eoy": 850,
    "active_mw_avg": 605,  # (360+850)/2
    "contracted_mw": 3100,
    "tech_equipment": 20.9,
    "total_ppe_gross": 33.9,
    "cip": 9.4,
    "rpo": 60.7,
    "deferred_rev": 8.2,
    "debt_facilities": 13.0,
}
print(f"  Revenue:              {fmt(fy25['revenue'])}")
print(
    f"  Cost of Rev:          {fmt(fy25['cost_of_revenue'])} ({fy25['cost_of_revenue'] / fy25['revenue']:.0%} of rev)"
)
print(f"  Gross Margin:         {1 - fy25['cost_of_revenue'] / fy25['revenue']:.0%}")
print(
    f"  Revenue / Avg MW:     ${fy25['revenue'] * 1000 / fy25['active_mw_avg']:.1f}M / MW"
)
print(f"  PP&E placed-in-svc:   {fmt(fy25['total_ppe_gross'] - fy25['cip'])}")
print(
    f"  Capex / EOY MW:       ${(fy25['total_ppe_gross'] - fy25['cip']) * 1000 / fy25['active_mw_eoy']:.1f}M / MW"
)

# =============================================================================
# 2026-2028 FORWARD PROJECTIONS
# =============================================================================
print("\n" + "=" * 80)
print("CRWV 2026-2028 FORWARD PROJECTIONS")
print("=" * 80)

# MW deployment trajectory (assume linear deployment from 850 → 3,100 over 3 years)
# Plus some new contracts on top → total 3,500 MW by 2028
mw_eoy = {2025: 850, 2026: 1700, 2027: 2500, 2028: 3300}
# Avg MW for revenue calc
mw_avg = {y: (mw_eoy[y - 1] + mw_eoy[y]) / 2 for y in [2026, 2027, 2028]}

# Revenue per MW: blended; rises with mix shift to GB300/Rubin
# 2025: $8.4M (Hopper-heavy)
# 2026: $10M (more GB200 + early GB300)
# 2027: $11M (GB300 dominant + early Rubin)
# 2028: $11.5M (Rubin ramp)
rev_per_mw = {2026: 10.0, 2027: 11.0, 2028: 11.5}

# Compute revenue
revenue = {y: mw_avg[y] * rev_per_mw[y] / 1000 for y in [2026, 2027, 2028]}

# Margin assumptions
gm_pct = {2026: 0.72, 2027: 0.73, 2028: 0.73}  # Slight expansion with scale
sga_pct = {2026: 0.08, 2027: 0.07, 2028: 0.06}  # SG&A leverage
dep_pct = {2026: 0.45, 2027: 0.42, 2028: 0.40}  # D&A pct of revenue

# Capex: build new MW
new_mw = {y: mw_eoy[y] - mw_eoy[y - 1] for y in [2026, 2027, 2028]}
capex_per_new_mw = 28  # $M/MW (CRWV asset-light, leases DC)
capex = {y: new_mw[y] * capex_per_new_mw / 1000 for y in [2026, 2027, 2028]}

# Debt + interest
# Assume debt grows to fund capex. Rough: 60% of capex from new debt.
debt_eoy = {2025: fy25["debt_facilities"]}
for y in [2026, 2027, 2028]:
    debt_eoy[y] = (
        debt_eoy[y - 1] + capex[y] * 0.6 - revenue[y] * 0.05
    )  # some debt paydown
interest_rate = 0.085  # SOFR+300 ~ 8.5%
interest_exp = {
    y: (debt_eoy[y - 1] + debt_eoy[y]) / 2 * interest_rate for y in [2026, 2027, 2028]
}

# P&L build
print(f"\n{'Metric':<25}{'2025A':>12}{'2026E':>12}{'2027E':>12}{'2028E':>12}")
print("-" * 73)
print(
    f"{'EOY MW':<25}{mw_eoy[2025]:>12,}{mw_eoy[2026]:>12,}{mw_eoy[2027]:>12,}{mw_eoy[2028]:>12,}"
)
print(
    f"{'Avg MW':<25}{fy25['active_mw_avg']:>12,}{int(mw_avg[2026]):>12,}{int(mw_avg[2027]):>12,}{int(mw_avg[2028]):>12,}"
)
print(
    f"{'Rev/MW ($M)':<25}{8.4:>12,.1f}{rev_per_mw[2026]:>12,.1f}{rev_per_mw[2027]:>12,.1f}{rev_per_mw[2028]:>12,.1f}"
)

print(
    f"\n{'Revenue ($B)':<25}{fy25['revenue']:>12,.1f}{revenue[2026]:>12,.1f}{revenue[2027]:>12,.1f}{revenue[2028]:>12,.1f}"
)
print(
    f"{'YoY Growth':<25}{'168%':>12}{revenue[2026] / fy25['revenue'] - 1:>11.0%}{revenue[2027] / revenue[2026] - 1:>11.0%}{revenue[2028] / revenue[2027] - 1:>11.0%}"
)

cor = {y: revenue[y] * (1 - gm_pct[y]) for y in [2026, 2027, 2028]}
gp = {y: revenue[y] - cor[y] for y in [2026, 2027, 2028]}
print(
    f"{'Cost of Revenue':<25}{fy25['cost_of_revenue']:>12,.1f}{cor[2026]:>12,.1f}{cor[2027]:>12,.1f}{cor[2028]:>12,.1f}"
)
print(
    f"{'Gross Profit':<25}{fy25['revenue'] - fy25['cost_of_revenue']:>12,.1f}{gp[2026]:>12,.1f}{gp[2027]:>12,.1f}{gp[2028]:>12,.1f}"
)

sga = {y: revenue[y] * sga_pct[y] for y in [2026, 2027, 2028]}
ebitda = {y: gp[y] - sga[y] for y in [2026, 2027, 2028]}
print(
    f"{'SG&A':<25}{0.55:>12,.1f}{sga[2026]:>12,.1f}{sga[2027]:>12,.1f}{sga[2028]:>12,.1f}"
)
print(
    f"{'EBITDA':<25}{(fy25['revenue'] - fy25['cost_of_revenue'] - 0.55):>12,.1f}{ebitda[2026]:>12,.1f}{ebitda[2027]:>12,.1f}{ebitda[2028]:>12,.1f}"
)
print(
    f"{'EBITDA Margin':<25}{(ebitda[2026] / revenue[2026]) * 0 + 0.62:>11.0%}{ebitda[2026] / revenue[2026]:>11.0%}{ebitda[2027] / revenue[2027]:>11.0%}{ebitda[2028] / revenue[2028]:>11.0%}"
)

dep = {y: revenue[y] * dep_pct[y] for y in [2026, 2027, 2028]}
ebit = {y: ebitda[y] - dep[y] for y in [2026, 2027, 2028]}
print(
    f"{'D&A':<25}{2.4:>12,.1f}{dep[2026]:>12,.1f}{dep[2027]:>12,.1f}{dep[2028]:>12,.1f}"
)
print(
    f"{'EBIT':<25}{0.7:>12,.1f}{ebit[2026]:>12,.1f}{ebit[2027]:>12,.1f}{ebit[2028]:>12,.1f}"
)

print(
    f"{'Interest Expense':<25}{1.0:>12,.1f}{interest_exp[2026]:>12,.1f}{interest_exp[2027]:>12,.1f}{interest_exp[2028]:>12,.1f}"
)
ebt = {y: ebit[y] - interest_exp[y] for y in [2026, 2027, 2028]}
tax = {y: max(0, ebt[y]) * 0.21 for y in [2026, 2027, 2028]}
ni = {y: ebt[y] - tax[y] for y in [2026, 2027, 2028]}
print(
    f"{'Pre-tax Income':<25}{(0.7 - 1.0):>12,.1f}{ebt[2026]:>12,.1f}{ebt[2027]:>12,.1f}{ebt[2028]:>12,.1f}"
)
print(
    f"{'Net Income':<25}{(0.7 - 1.0):>12,.1f}{ni[2026]:>12,.1f}{ni[2027]:>12,.1f}{ni[2028]:>12,.1f}"
)

print(
    f"\n{'Capex ($B)':<25}{(fy25['total_ppe_gross'] - 12.9):>12,.1f}{capex[2026]:>12,.1f}{capex[2027]:>12,.1f}{capex[2028]:>12,.1f}"
)
print(
    f"{'Net Debt EOY':<25}{debt_eoy[2025]:>12,.1f}{debt_eoy[2026]:>12,.1f}{debt_eoy[2027]:>12,.1f}{debt_eoy[2028]:>12,.1f}"
)

# =============================================================================
# VALUATION
# =============================================================================
print("\n" + "=" * 80)
print("VALUATION: Multi-method")
print("=" * 80)

# Shares outstanding ~ 480M (rough estimate post-IPO)
shares = 0.48  # billion

print(f"\nAssumed shares outstanding: {shares * 1000:.0f}M")
print(
    f"\n{'Method':<35}{'Multiple':>15}{'EV ($B)':>15}{'Equity ($B)':>15}{'$/Share':>15}"
)
print("-" * 95)

methods = [
    ("EV/Sales 2026 (low)", 4, revenue[2026]),
    ("EV/Sales 2026 (mid)", 6, revenue[2026]),
    ("EV/Sales 2026 (high)", 8, revenue[2026]),
    ("EV/Sales 2027 (low)", 3, revenue[2027]),
    ("EV/Sales 2027 (mid)", 4.5, revenue[2027]),
    ("EV/Sales 2027 (high)", 6, revenue[2027]),
    ("EV/EBITDA 2027 (low)", 8, ebitda[2027]),
    ("EV/EBITDA 2027 (mid)", 12, ebitda[2027]),
    ("EV/EBITDA 2027 (high)", 16, ebitda[2027]),
]

for name, mult, base in methods:
    ev = mult * base
    eq = ev - debt_eoy[2026]  # use EOY 2026 debt for fwd val
    ps = eq / shares
    print(f"{name:<35}{mult:>15,.1f}x{ev:>15,.1f}{eq:>15,.1f}{ps:>15,.0f}")

print(f"\n{'=' * 80}")
print("KEY INSIGHTS:")
print(f"{'=' * 80}")
print(
    f"  RPO/Forward Rev coverage:     {fy25['rpo'] / revenue[2026]:.1f}x 2026E revenue"
)
print(
    f"  RPO duration locks revenue:   {fy25['rpo'] / 12.1:.1f} years at $12.1B/yr run-rate"
)
print("  Customer A (MSFT) at 68% A/R: extreme concentration risk")
print("  Capex + Debt = self-funding only if EBITDA grows 3x by 2027")
print("  GPU useful life 6yr vs 5yr industry: $300-500M annual EPS protection")
print(
    "  Vera Rubin transition late 2026: H100/H200 (~$8B asset) impairment risk 30-50%"
)
