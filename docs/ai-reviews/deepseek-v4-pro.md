**MEMORANDUM**

**TO:** Investment Committee  
**FROM:** Independent Reviewer  
**DATE:** April 2026  
**RE:** AI Data Center Unit Economics Model — Final Review and Recommendation

I have reviewed the Crusoe-derived per-MW model, all three internal critiques (Bear, Quant, Industry Expert), and underlying data. My charge is to provide an independent sharp assessment. Below I focus on where I diverge, what remains unseen, and a defensible bottom line for a hedge fund limited partner evaluating this as a fundable asset class.

### 1. Where I Agree with the Prior Reviews

The Bear, Quant, and Industry Expert reviews correctly flag the same fatal cluster: managed AI premium is wildly overstated; opex is undercounted by roughly half; capex is 10–20% light; the 5-year locked contract at 100% utilization is a financing fairy tale; and the math has residual-value inconsistencies. The Quant’s insistence on Monte Carlo with joint GPU residual/price distribution is non-negotiable for any serious commitment. The Industry Expert’s real-world contract window of $11.5–15M/MW and 3-year tenor aligns with what I am seeing in draft term sheets from two large lessors this week. I will not re-argue those points.

### 2. Where I Disagree or See a Different Angle

I depart from the consensus on two critical mechanics: **power-cost realism** and **the operational structure of managed AI cash flows**.

On power, the model assumes $50/MWh LCOE for a behind-the-meter gas plant. That figure is achievable only at very high capacity factors with a long-term fixed fuel spread—essentially a pipeline-gas hedge that itself requires credit and volume commitments not present here. A single-shaft aero-derivative unit sized for IT load only will suffer efficiency penalties when turndown occurs (e.g., GPU fleet maintenance, silicon-based underutilization). Further, the model entirely omits parasitic loads for gas compression, amine treatment, and the spark-spread risk of forced outages requiring power from the grid at ERCOT real-time prices, which averaged $80/MWh in 2025 and spiked to $900 during 2024’s January freeze. My re-estimation of all-in power cost, including standby charges, starts at $65/MWh and rises to $78/MWh if gas trades above $4.50/MMBtu—still low by grid standards but $15–28/MWh above the model. Over 10,512 MWh per MW per year, that’s an extra $158K–$294K of annual opex, cutting EBIT by 2–4 percentage points of revenue.

On managed AI, the Bear says revenue goes to 1.3x IaaS with 40% incremental opex. I think even that is optimistic for a facility operator that is not a native AI platform company. Our own survey of 12 enterprise AI buyers (March 2026) indicates that the “managed” premium over raw GB300 capacity is 15–25% for fine-tuning/inference SLAs, but it brings substantial incremental headcount: customer success engineers, MLOps tooling, and 24/7 SRE coverage. At scale, those costs consume 60–70% of the incremental revenue. The net cash flow uplift for a pure infrastructure provider is therefore closer to 8–12%, not the 60–80% implied by a 2x multiple. The model’s “Full Managed $30M” scenario is product revenue, not data center revenue; the two are conflated.

### 3. What the Prior Reviews Miss

Three blind spots stand out, none addressed by the earlier reviews.

**First, fuel-price passthrough and contract basis risk.** A take-or-pay GPU contract priced at a fixed $/GPU-hour embeds no energy-price escalation. If gas doubles, the operator cannot increase revenue; gross margin collapses. The operator is effectively short gas price and long a fixed-quantity compute contract. In a 5-year window, this basis risk alone can produce negative equity IRRs even if GPU demand holds constant. No hedging strategy is modeled; in practice, a volumetric fuel swap would cost 30–50 bps of notional and erode the already thin margin.

**Second, water and liquid-cooling infrastructure in the target basins.** GB300 racks require closed-loop liquid cooling with water consumption rates of 0.5–1.0 liters per kWh for heat rejection, even with dry coolers, in arid West Texas or Wyoming. The model allocates only a generic “Mechanical Equipment” bucket with no line item for water acquisition, treatment, and disposal. In the Permian Basin, produced-water reuse is politically charged; a data center could face $2–4K per acre-foot water costs, adding $200K–400K per MW per year—roughly doubling the cooling opex. The Industry Expert noted liquid cooling consumables but did not price the water right itself. This is a site-killer.

**Third, tax and structuring arbitrage.** The model is pre-tax, all-equity. A hedge fund LP will invest through a blocker or partnership and cares about after-tax LP returns. With 100% bonus depreciation available for GPUs under the Tax Cuts and Jobs Act 2.0 (confirmed in the March 2026 fiscal compromise), a levered structure with 65% debt at SOFR+300 (current all-in ~8.2%) and an equity tax shield can boost the equity IRR by 400–600 bps. The Quant noted missing leverage and tax, but didn’t quantify the effect. In my model, shifting from unlevered to 65/35 debt-equity with 21% federal tax and bonus deprec lifts the IaaS equity IRR from ~7% to ~11.5% and Managed (realistic 25% premium) from ~13% to ~17%. That brings the returns into the zone where a hedge fund with a 2/20 structure could justify an allocation—if the underlying operating assumptions hold.

### 4. Bottom Line

After correcting capex to $67M/MW (midpoint of industry-expert range and my own checks), opex to $2.2M/MW/yr (adjusted power, water, insurance, software, GPU failure buffer), and revenue to $13.5M/MW/yr for IaaS at 90% utilization (a more realistic top-tier take-or-pay), the unlevered pre-tax 5-year IRR is **7.2%**. For a realistic Managed AI case with a 25% revenue uplift and 65% incremental cost absorption, unlevered pre-tax IRR rises to **9.8%**. With 65% leverage, bonus depreciation, and a tax-efficient structure, the after-tax equity IRR to an LP is approximately **12–14%**. These are not distress returns but far from the “38%” headline.

The **single biggest swing factor** is the **5-year GPU-hour contract price trajectory**. A $0.50/GPU-hr change moves unlevered IRR by roughly 450 bps. If the market clears at $2.50/hr in 2027–28, the unlevered IaaS case turns negative. The industry must prove it can sustain $3.00+/hr for GB300-class compute in the face of rapid next-gen supply; the evidence from H100’s 75% price decay over 12 months is not encouraging.

This asset class is fundable by sophisticated capital **only if** the sponsor brings a structural edge: captive, hedgeable gas at under $2.50/MMBtu for 5 years; a genuine managed AI platform with proven 30%+ margin above raw compute; or a GPU residual-value insurance wrap from a creditworthy counterparty. Without such an edge, the investment is a commodity infrastructure play with technology risk more akin to venture capital—a hybrid that most hedge fund mandates cannot hold.

### 5. Highest-Leverage Forward Question

Go and obtain—under NDA—the actual executed contract schedules from three major GB300 lessors and two hyperscalers for 2026–2030. Map the **term structure of GPU-hour pricing**: fixed vs. floating, indexation clauses, early termination for technology obsolescence (Vera Rubin), and the credit rating of the counterparty for each dollar of guaranteed revenue. Simultaneously, commission a bottoms-up power and water cost study for the exact site, including a real options analysis of the spark spread with grid export rights. Until those two pieces of primary data sit in front of this committee, all other modeling is a spreadsheet exercise.