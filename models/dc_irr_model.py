#!/usr/bin/env python3
"""
Comprehensive AI Data Center Unit Economics Model
Per-MW basis, 5-year horizon, GB300 NVL72 with behind-the-meter gas.

3 scenarios: Bull (Crusoe slide) / Base (4-AI consensus + reality) / Bear (CRWV-style)
Each computes: NPV, IRR, MOIC, Payback, ROIC, sensitivity table.

All assumptions documented inline with source attribution.
"""


def npv(rate, cashflows):
    """NPV with cashflows[0] at t=0."""
    return sum(cf / (1 + rate) ** t for t, cf in enumerate(cashflows))


def irr(cashflows, guess=0.1):
    """Compute IRR via Newton-Raphson + bisection fallback."""
    # Try Newton first
    rate = guess
    for _ in range(100):
        f = npv(rate, cashflows)
        df = sum(-t * cf / (1 + rate) ** (t + 1) for t, cf in enumerate(cashflows))
        if abs(df) < 1e-12:
            break
        new_rate = rate - f / df
        if abs(new_rate - rate) < 1e-8:
            return new_rate
        rate = new_rate
    # Bisection fallback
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


def payback(cashflows):
    """Returns year (with fractional) when cumulative CF turns positive."""
    cum = 0
    for t, cf in enumerate(cashflows):
        cum_prev = cum
        cum += cf
        if cum >= 0 and cum_prev < 0:
            # Linear interpolate within year
            frac = -cum_prev / cf if cf != 0 else 0
            return t - 1 + frac
    return float("inf")


def build_cf(capex, revenue_path, opex, residual_y5):
    """Year 0 = capex, Year 1-5 = revenue - opex, Year 5 includes residual."""
    cf = [-capex]
    for t in range(5):
        rev = revenue_path[t]
        op_cf = rev - opex
        if t == 4:  # Year 5 (last year)
            op_cf += residual_y5
        cf.append(op_cf)
    return cf


def print_scenario(name, params):
    print(f"\n{'=' * 78}")
    print(f"  {name}")
    print(f"{'=' * 78}")

    # Cash flow construction
    cf = build_cf(
        params["capex"],
        params["revenue_path"],
        params["opex"],
        params["residual_y5"],
    )

    # Year-by-year table
    print(
        f"\n{'Year':<6}{'Revenue':>10}{'Opex':>10}{'Residual':>12}{'Net CF':>12}{'Cum CF':>12}"
    )
    print("-" * 62)
    cum = 0
    print(f"{'Y0':<6}{'':>10}{'':>10}{'':>12}{cf[0]:>12,.2f}{cf[0]:>12,.2f}")
    cum = cf[0]
    for t in range(5):
        rev = params["revenue_path"][t]
        op = params["opex"]
        resid = params["residual_y5"] if t == 4 else 0
        net = cf[t + 1]
        cum += net
        print(
            f"{'Y' + str(t + 1):<6}{rev:>10,.2f}{op:>10,.2f}{resid:>12,.2f}{net:>12,.2f}{cum:>12,.2f}"
        )
    print("-" * 62)
    print(
        f"{'TOTAL':<6}{sum(params['revenue_path']):>10,.2f}{params['opex'] * 5:>10,.2f}{params['residual_y5']:>12,.2f}{sum(cf):>12,.2f}"
    )

    # Valuation metrics (UNLEVERED PRE-TAX)
    print("\n--- UNLEVERED PRE-TAX METRICS ---")
    for r in [0.06, 0.08, 0.10, 0.12, 0.15]:
        v = npv(r, cf)
        print(f"  NPV @ {r:.0%}: ${v:>+8,.2f}M")
    irr_val = irr(cf)
    print(f"  IRR:        {irr_val:.2%}")
    print(f"  MOIC:       {sum(cf[1:]) / abs(cf[0]):.2f}x")
    print(f"  Payback:    {payback(cf):.2f} years")
    print(f"  5Y ROI:     {(sum(cf[1:]) - abs(cf[0])) / abs(cf[0]):+.1%}")

    # AFTER-TAX (with depreciation tax shield)
    print("\n--- AFTER-TAX METRICS (21% federal) ---")
    tax_rate = 0.21
    # Depreciation: GPU 5yr SL to 20% salvage, DC 15yr SL to 30% salvage
    gpu_capex = params.get("gpu_capex", 0)
    dc_capex = params.get("dc_capex", 0)
    other_it = params.get("other_it", 0)
    annual_dep = (
        (gpu_capex * 0.80) / 5  # GPU depr to 20% salvage
        + (other_it * 1.0) / 5  # Other IT depr to 0%
        + (dc_capex * 0.70) / 15  # DC depr to 30% salvage
    )
    cf_at = [cf[0]]
    for t in range(5):
        rev = params["revenue_path"][t]
        op = params["opex"]
        ebit = rev - op - annual_dep
        tax = max(0, ebit) * tax_rate
        op_cf_at = rev - op - tax
        if t == 4:
            op_cf_at += params["residual_y5"]
        cf_at.append(op_cf_at)
    print(f"  Annual Depreciation: ${annual_dep:.2f}M")
    irr_at = irr(cf_at)
    print(f"  IRR (after-tax):  {irr_at:.2%}")
    print(f"  NPV @ 10% (AT):   ${npv(0.10, cf_at):+,.2f}M")

    # LEVERED EQUITY (65% debt, 8% rate, interest-only)
    print("\n--- LEVERED EQUITY METRICS (65% debt @ 8%) ---")
    debt = abs(cf[0]) * 0.65
    equity_in = abs(cf[0]) - debt
    int_pmt = debt * 0.08
    cf_eq = [-equity_in]
    for t in range(5):
        rev = params["revenue_path"][t]
        op = params["opex"]
        ebit = rev - op - annual_dep
        ebt = ebit - int_pmt
        tax = max(0, ebt) * tax_rate
        ni = ebt - tax
        eq_cf = ni + annual_dep  # Add back non-cash dep
        if t == 4:
            eq_cf += params["residual_y5"] - debt  # Repay debt at exit
        cf_eq.append(eq_cf)
    print(f"  Equity in:        ${equity_in:.2f}M")
    print(f"  Debt:             ${debt:.2f}M @ 8% = ${int_pmt:.2f}M/yr interest")
    irr_eq = irr(cf_eq)
    print(f"  Equity IRR:       {irr_eq:.2%}")
    print(f"  Equity MOIC:      {sum(cf_eq[1:]) / abs(cf_eq[0]):.2f}x")

    return {
        "cf": cf,
        "irr_unlev_pretax": irr_val,
        "irr_at": irr_at,
        "irr_eq": irr_eq,
        "npv_10": npv(0.10, cf),
    }


# ============================================================================
# SCENARIOS
# ============================================================================

# -----------------------------------------------------------------------------
# BULL (Crusoe Slide as-is) — 100% GB300, $15M IaaS, 100% util, no decay
# Source: Crusoe presentation Stanford MS&E 435 Class #3, Spring 2026
# -----------------------------------------------------------------------------
BULL_IAAS = {
    "name": "BULL: Crusoe Slide IaaS (literal)",
    "gpu_capex": 30.0,  # GB300 ~$55K × 540 GPU/MW
    "other_it": 10.0,  # Networking $4 + CPU/Storage $3 + In-Room $3 = $10
    "dc_capex": 19.0,  # DC + BTM gas $19.2M (slide)
    "capex": 59.0,
    "revenue_path": [15.0, 15.0, 15.0, 15.0, 15.0],  # Flat
    "opex": 1.1,
    "residual_y5": 6.0,  # 20% × $30M GPU only (slide implicit)
}

BULL_MANAGED = {
    "name": "BULL: Crusoe Slide Managed AI (100% premium)",
    "gpu_capex": 30.0,
    "other_it": 10.0,
    "dc_capex": 19.0,
    "capex": 59.0,
    "revenue_path": [30.0, 30.0, 30.0, 30.0, 30.0],
    "opex": 1.1,
    "residual_y5": 6.0,
}


# -----------------------------------------------------------------------------
# BASE (4-AI consensus + reality) — 100% GB300 but realistic costs/decay
# Sources:
#   - Capex +$3M: 4-AI industry expert (switchgear lead time, liquid cooling CDU, pipeline)
#   - Opex +$1.4M: Meta H100 9% failure rate × $55K + power $60/MWh + staffing
#   - Util 80%: SemiAnalysis cluster utilization data
#   - Price decay -10%/yr Y3+: NVDA Vera Rubin late 2026; H100 history (-75% in 18mo)
#   - Y5 residual: GPU 10% (4-AI consensus) + DC shell 50% × $22M
# -----------------------------------------------------------------------------
def revenue_decay(start, decay, util, years=5):
    return [start * (1 - decay) ** t * util for t in range(years)]


BASE_IAAS = {
    "name": "BASE: GB300 BTM Realistic IaaS",
    "gpu_capex": 30.0,
    "other_it": 12.0,
    "dc_capex": 22.0,
    "capex": 64.0,
    # $14M start GB300 contract price (4-AI Industry Expert) × 80% util × decay
    "revenue_path": revenue_decay(14.0, 0.10, 0.80),
    "opex": 2.5,
    "residual_y5": 3.0 + 11.0,  # GPU 10% + DC 50% × $22M
}

BASE_MANAGED = {
    "name": "BASE: GB300 BTM Realistic Managed (25% premium)",
    "gpu_capex": 30.0,
    "other_it": 12.0,
    "dc_capex": 22.0,
    "capex": 64.0,
    # 25% revenue uplift, +30% opex (more eng/SRE)
    "revenue_path": [v * 1.25 for v in revenue_decay(14.0, 0.10, 0.80)],
    "opex": 3.25,  # $2.5 base × 1.30
    "residual_y5": 3.0 + 11.0,
}

# -----------------------------------------------------------------------------
# BEAR (CRWV-style mixed fleet, asset-light) — confirmed from CRWV FY2025 10-K
# Sources:
#   - GPU mix 30-40% Hopper / 50% GB200 / <10% GB300
#   - $20.9B tech equipment / 850 MW running = $24.6M/MW
#   - $5.1B revenue / ~605 MW avg = $8.4M/MW blended
#   - Cost of revenue $1.45B / $5.1B = 28% COGS
#   - 6-year GPU useful life (more aggressive than 5)
#   - All DC leased — no shell capex, but higher opex
# -----------------------------------------------------------------------------
BEAR_CRWV = {
    "name": "BEAR: CRWV-style mixed fleet (asset-light)",
    "gpu_capex": 20.0,  # blended H100 + GB200 + minor GB300
    "other_it": 7.0,  # network/storage
    "dc_capex": 0.0,  # CRWV leases all DC
    "capex": 27.0,
    # CRWV blended $8.4M, accelerating to $11M with mix shift, then decay
    "revenue_path": [8.4, 9.5, 10.0, 9.0, 8.0],
    "opex": 4.5,  # Includes colo lease (~$2M) + everything else
    "residual_y5": 1.5,  # GPU only, 7.5% residual
}


# ============================================================================
# RUN ALL SCENARIOS
# ============================================================================

print("\n" + "#" * 78)
print("# AI DATA CENTER PER-MW UNIT ECONOMICS")
print("# 5-Year horizon, USD millions, no inflation, no FX")
print("# Date: April 2026")
print("#" * 78)

results = {}
for s in [BULL_IAAS, BULL_MANAGED, BASE_IAAS, BASE_MANAGED, BEAR_CRWV]:
    results[s["name"]] = print_scenario(s["name"], s)

# ============================================================================
# SUMMARY TABLE
# ============================================================================
print("\n\n" + "=" * 90)
print(" SUMMARY TABLE: ALL SCENARIOS")
print("=" * 90)
print(f"\n{'Scenario':<55}{'IRR (Unlev)':>12}{'NPV@10%':>12}{'Eq IRR':>12}")
print("-" * 90)
for name, r in results.items():
    print(
        f"{name:<55}{r['irr_unlev_pretax']:>11.1%}{r['npv_10']:>+11,.1f}M{r['irr_eq']:>11.1%}"
    )

# ============================================================================
# SENSITIVITY: BASE IaaS — Revenue × Utilization
# ============================================================================
print("\n\n" + "=" * 90)
print(" SENSITIVITY: BASE Case IaaS — Year-1 Revenue × Utilization")
print(" (output = unlevered pre-tax IRR)")
print("=" * 90)

print(f"\n{'Util →':<10}", end="")
for u in [0.70, 0.80, 0.85, 0.90, 1.00]:
    print(f"{u:>8.0%}", end="")
print()
print("-" * 60)

for rev_start in [10, 12, 14, 16, 18, 20]:
    print(f"${rev_start}M start  ", end="")
    for u in [0.70, 0.80, 0.85, 0.90, 1.00]:
        params = dict(BASE_IAAS)
        params["revenue_path"] = revenue_decay(rev_start, 0.10, u)
        cf = build_cf(
            params["capex"],
            params["revenue_path"],
            params["opex"],
            params["residual_y5"],
        )
        try:
            r = irr(cf)
            print(f"{r:>8.1%}", end="")
        except:
            print("    n/a", end="")
    print()

# ============================================================================
# SENSITIVITY: BASE — Capex × Price Decay
# ============================================================================
print("\n\n" + "=" * 90)
print(" SENSITIVITY: BASE Case IaaS — Total Capex × Annual Price Decay")
print("=" * 90)

print(f"\n{'Decay →':<12}", end="")
for d in [0.00, 0.05, 0.10, 0.15, 0.20]:
    print(f"{d:>8.0%}", end="")
print()
print("-" * 60)

for capex in [55, 60, 64, 68, 72]:
    print(f"${capex}M cap   ", end="")
    for d in [0.00, 0.05, 0.10, 0.15, 0.20]:
        params = dict(BASE_IAAS)
        params["capex"] = capex
        params["revenue_path"] = revenue_decay(14.0, d, 0.80)
        cf = build_cf(
            params["capex"],
            params["revenue_path"],
            params["opex"],
            params["residual_y5"],
        )
        try:
            r = irr(cf)
            print(f"{r:>8.1%}", end="")
        except:
            print("    n/a", end="")
    print()

print("\n\nDone.")
