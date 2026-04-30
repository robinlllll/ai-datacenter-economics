# AI Data Center Unit Economics Model — Complete Explicit Assumptions

**Source:** Crusoe presentation, Stanford MS&E 435 Class #3 (Spring 2026, Apoorv Agrawal)
**Cross-reference:** SemiAnalysis (onsite gas deep-dive, ClusterMAX, GPU rental index)
**Date of analysis:** April 2026
**Scope:** Per-MW unit economics for behind-the-meter gas-powered AI data center deployment with NVIDIA GB300 NVL72 GPUs

---

## 1. Use Case & Scope

| Item | Assumption |
|------|------------|
| Hardware | NVIDIA GB300 NVL72 (latest gen, post Blackwell Ultra) |
| Power source | Behind-the-meter natural gas turbine (NOT grid) |
| Site | US, likely TX / ND / WY (Crusoe's typical locations) |
| Cooling | Liquid cooling required for GB300 (~130-140 kW/rack) |
| Project life | 5 years (matches SemiAnalysis-quoted GB300 contract term) |
| Time horizon | 2026 USD, no inflation adjustment |
| Unit | Per MW IT load (not facility load) |
| Customer model | Wholesale / dedicated capacity, not multi-tenant |

---

## 2. Capex Assumptions: Total $59M / MW

### 2.1 Data Center Build with Onsite Gas Plant: $19.2M / MW

| Component | $M/MW | % | Notes |
|-----------|-------|---|-------|
| Labor | 4.7 | 24% | US construction labor 2026 wages |
| Materials | 3.9 | 20% | Steel, concrete, copper, aluminum |
| Gas Plant | 3.0 | 16% | Behind-the-meter turbine; SemiAnalysis benchmark $1.5-2.0M (aero/recip) or $3-4M (fuel cell) |
| Tenant Fitout | 2.6 | 14% | Customer-specific build-out |
| Electrical Equipment | 1.8 | 9% | Transformers, switchgear, UPS |
| Mechanical Equipment | 1.7 | 9% | Cooling, HVAC, plumbing |
| Soft Costs | 1.5 | 8% | Design, permits, consulting |
| **Total** | **$19.2** | 100% | |

### 2.2 IT Capex: $40M / MW

| Component | $M/MW | % | Notes |
|-----------|-------|---|-------|
| GPU | 30.0 | 75% | ~540 GB300 GPUs/MW × ~$55K/GPU |
| Networking | 4.0 | 10% | InfiniBand Quantum-X800 / NVLink switches |
| CPU/Storage | 3.0 | 8% | Grace CPU, NVMe storage |
| In-Room Capex | 3.0 | 7% | PDUs, racks, liquid cooling manifolds |
| Deployment Labor/Shipping | 1.0 | 3% | Logistics + on-site integration |
| **Total** | **$40.0** | 100% | |

### 2.3 Implicit Density Calculation

- 1 GB300 NVL72 rack = 72 GPUs, ~130-140 kW
- 1 MW IT = ~7-8 NVL72 racks
- **= ~540 GB300 GPUs per MW**
- GPU price reverse-engineered: $30M / 540 = **$55,556/GPU** (consistent with NVDA street pricing)

---

## 3. Opex Assumptions: $1.1M / MW / Year

### 3.1 Component Breakdown (my reverse-engineered)

| Component | Estimated $M/MW/yr | Implicit Inputs |
|-----------|-------------------|-----------------|
| Power | ~$0.55 | PUE 1.20, electricity $50/MWh, 8760 hrs |
| Networking transit | ~$0.10 | |
| Labor | ~$0.15 | Shared NOC, amortized per MW |
| GPU insurance | ~$0.15 | ~0.5% of GPU value |
| Maintenance | ~$0.10 | |
| **Total** | **$1.10** | |

### 3.2 Power Cost Detail

- PUE assumed: 1.20 (industry top-quartile for liquid-cooled)
- Electricity cost assumed: $50/MWh (LCOE for behind-the-meter gas)
- Annual MWh per MW IT: 1 × 8760 × 1.20 = 10,512 MWh
- Power cost = 10,512 × $50 = $525,600/MW = **$0.53M/MW**

---

## 4. Revenue Assumptions

### 4.1 IaaS Pricing: $15M / MW / Year

**Source:** SemiAnalysis estimated April '26 5Y GB300 contract price (slide footnote)

**Reverse-engineered $/GPU-hour:**
- $15M / 540 GPU / 8760 hours = **$3.17/GPU-hr**
- Implies 100% utilization (8760 billed hours)

**Industry benchmark:** SemiAnalysis says "AI cloud revenue $10-12B per GW annually" = **$10-12M/MW** (general fleet, not GB300)

### 4.2 Managed AI Premium: 100% over IaaS

**Source:** Slide footnote — "Based on Managed AI premium of up to 100% over IaaS rates"

**Total revenue scenarios:**
- IaaS only: **$15M/MW/yr**
- With Managed AI: **$30M/MW/yr** (additional $15M for software services on top of bare-metal)

### 4.3 Implicit Revenue Assumptions

- 100% utilization (8760 billed hours per year)
- Day-1 utilization (no ramp period)
- Price held flat for 5 years (no decay, no renegotiation)
- Customer signs 5-year take-or-pay
- No customer default
- Single customer or sold-out fleet

---

## 5. Depreciation Assumptions

| Asset | Useful Life | Salvage Value | Annual D&A |
|-------|-------------|---------------|-----------|
| GPU | 5 years | 20% ($6M) | $4.8M (or $6M if straight-line to zero) |
| Other IT (network, CPU, storage) | 5 years | 0% | $2.0M |
| Building + Power Plant | 15 years | 30% | $1.27M |
| **Total** | | | **$8.07-9.27M/MW/yr** |

---

## 6. Financial Parameters

| Parameter | Assumption | Real-World Range |
|-----------|------------|------------------|
| Discount rate | 10% | Hyperscaler PF: 6-8%; spec build: 12-15% |
| Capital structure | 100% equity | Real PF: 65-75% debt at SOFR+250-350bps |
| Tax rate | 0% (pre-tax) | 21% federal + 5-8% state |
| Inflation | 0% | 2-3% |
| FX | USD only | |
| MACRS depreciation | Not modeled | GPUs qualify for 5-yr MACRS + bonus dep |

---

## 7. Customer & Demand Assumptions

| Assumption | Value |
|------------|-------|
| Contract length | 5 years take-or-pay |
| Customer credit | Implied AAA (no default modeled) |
| Price reset clauses | None |
| Day-1 utilization | 100% |
| Steady-state utilization | 100% |
| Customer concentration | Single customer or fully-sold |

---

## 8. Excluded Costs (Potential Blind Spots)

The following are **NOT** in the model but are real-world costs:

1. **Land** — Acquisition or long-term lease
2. **Permitting risk** — EPA Tier 4, water rights, community pushback
3. **Grid interconnection** — ERCOT/MISO interconnect queue 4-6 years for backup/export
4. **Fiber connectivity** — Dark/lit transport, peering ($500K-1M/yr per major peer)
5. **Software licensing** — NVIDIA AI Enterprise, Run:AI, Slurm, observability ($200-400K/MW/yr)
6. **GPU failure replacement** — Meta disclosed 9% annual H100 failure rate; at $55K × 9% × 540 = $2.7M/MW/yr UNBUDGETED
7. **SG&A** — Sales, marketing, G&A allocation
8. **Sales commissions** — 8-12% of contract value typical
9. **Working capital** — AR/AP timing
10. **Property tax** — 1-2% of $59M = $590K-1.2M/yr
11. **Insurance** — Cyber, business interruption (beyond GPU insurance)
12. **Mid-cycle GPU upgrade** — Vera Rubin landing late 2026; customers may demand mid-contract refresh
13. **Switchgear/transformer lead times** — 60-90 weeks; expedite premium 30-40%
14. **Liquid cooling consumables** — Glycol/water mix, filter changes, leak remediation
15. **Pipeline tap & gas treatment** — $3-5M/MW if not co-located with midstream

---

## 9. Computed Outputs (As Stated in Slide / My Initial Model)

### 9.1 Cash Flow Structure

**IaaS scenario ($15M revenue):**
- Year 0: -$59M (capex)
- Years 1-4: +$13.9M each ($15M - $1.1M opex)
- Year 5: +$13.9M + $6M residual = +$19.9M

**Managed AI scenario ($30M revenue):**
- Year 0: -$59M
- Years 1-4: +$28.9M
- Year 5: +$28.9M + $6M residual = +$34.9M

### 9.2 Claimed Returns

| Scenario | 5Y NPV @10% | IRR | Payback |
|----------|-------------|-----|---------|
| IaaS-only ($15M) | -$6M | ~6% | 4.2 years |
| Mixed ($22.5M) | +$32M | ~22% | 2.7 years |
| Full Managed ($30M) | +$72M | ~38% | 2.0 years |

### 9.3 Known Math Issues (per quant audit)

- NPV for IaaS recomputed at -$2.58M (not -$6M); residual treatment inconsistent
- IRR for IaaS recomputed at 8.6% (not 6%); IRR was computed without residual, NPV with
- IRR for Mixed: 25.6% (not 22%)
- IRR for Full Managed: 39.5% (not 38%)
- Depreciation to salvage mis-specified: should be ($30M-$6M)/5 = $4.8M/yr, not $6M/yr
- No tax modeling
- No leverage modeling

---

## 10. Reference Industry Data Points

| Data Point | Value | Source |
|------------|-------|--------|
| H100 1-year rental rate decay 2024-2025 | $8/hr → $2/hr (-75%) | SemiAnalysis |
| Crusoe 2024 actual revenue | $276M | Sacra |
| Crusoe 2025E revenue | ~$500M | Sacra |
| Crusoe 2026E revenue | $2B (Abilene contributes $250M) | Sacra |
| Crusoe power pipeline | >45 GW | Crusoe IR |
| CoreWeave (CRWV) trailing revenue multiple | 7x | Public market |
| AI Cloud industry revenue benchmark | $10-12M/MW/yr | SemiAnalysis |
| Behind-the-meter gas LCOE (real) | $45-60/MWh | Industry expert |
| GB300 NVL72 rack street price | $3.5-3.9M (72 GPUs) | Industry expert |
| 5-year GB300 contract market price (April 2026) | $2.50-3.20/GPU-hr | Industry expert |
| Vera Rubin launch | Late 2026 / Early 2027 | NVDA roadmap |

---

## 11. Three Pre-Existing Reviews (Internal)

### Bear-case findings
- Stacked adverse case: -$26M/MW (negative IRR / capital impairment)
- Realistic IaaS IRR: 6-11% unlevered pre-tax
- Realistic Managed IRR: 12-16% (not 38%)
- Managed AI is "1.3x revenue + 40% incremental opex" not "2x revenue"

### Quant-audit findings
- Math errors in NPV/IRR (residual treatment)
- Missing Monte Carlo (price σ ≈ 35%, utilization mode 85%)
- Joint distribution needed: GPU residual ↔ price/hour (perfectly correlated, modeled independent)
- Need terminal value beyond 5 years for non-GPU stack
- No leverage / no tax — non-decision-grade

### Industry-expert findings
- Real Capex 2026: $62-72M/MW (model 10-20% light)
- Real Opex 2026: $2.0-2.5M/MW/yr (model 2x light)
- Real 5Y GB300 contract: $11.5-15M/MW (top requires AAA credit)
- Managed AI premium: 20-40% real (not 100%)
- 3-year contracts now market norm, not 5-year (Vera Rubin transition fear)
- Three changes that would change my mind:
  1. AAA 5-year take-or-pay ≥$14M/MW with refresh cost-sharing
  2. Captive cheap power: stranded gas <$1.50/MMBtu or PPA <$35/MWh
  3. Proven managed AI book already generating that 100% premium

---

## Your Task

You are reviewing this AI data center unit economics model. Three internal reviews (bear, quant, industry expert) have been done. Your job is to provide an INDEPENDENT, SHARP review.

Write 600-1000 words covering:

1. **Where do you AGREE with the prior reviews?** (briefly — don't restate)

2. **Where do you DISAGREE or have a different angle?** Be specific.

3. **What do the prior reviews MISS?** What's the blind spot?

4. **Your bottom line:**
   - Realistic 5Y IRR for a hedge fund LP after all corrections
   - Single biggest swing factor (one variable that matters most)
   - Should this asset class be fundable at all by sophisticated capital?

5. **Highest-leverage forward question:** What should the analyst go research next to materially de-risk or improve confidence in this thesis?

Be quantitative. Quote dollar figures. No bullet salad. Write like an institutional memo.
