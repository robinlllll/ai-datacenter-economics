**MEMORANDUM**

**TO:** Investment Committee  
**FROM:** Independent Underwriting Review  
**DATE:** April 2026  
**SUBJECT:** Unit Economics Audit — Crusoe 1MW Behind-the-Meter Gas AI Data Center 

**1. Points of Agreement with Prior Reviews**
The prior internal reviews correctly identify that the baseline model is structurally overly optimistic and mathematically flawed. I agree entirely with the industry expert that a 100% "Managed AI" revenue premium ($15M additional revenue) with zero corresponding increase in operating expenses is a fantasy; providing PaaS/SaaS layers requires intense engineering headcount and expensive software licensing (e.g., Slurm, Base Command). I also agree with the quant review regarding the mishandling of residual values and depreciation math, which artificially inflated the stated IaaS IRR from 6% to 8.6%, and with the bear case that realistic unlevered returns for bare-metal IaaS sit in the mid-single digits under current assumptions.

**2. Divergent Angles and Disagreements**
Where I diverge from the internal reviews is in their impulse to "fix" the static inputs rather than challenge the structural logic of the deployment. 

First, the industry expert claims the $19.2M/MW facility Capex is 10-20% too light. I disagree; Crusoe’s specific expertise is in modular, ruggedized, off-grid deployments. Stripping out grid interconnection, massive centralized switchgear, and traditional Tier III core-and-shell architecture makes $19.2M/MW highly achievable. However, the expert misses the *trade-off* for this cheap Capex: impaired reliability. 

Second, the quant review calls for a Monte Carlo simulation. This is a distraction. Wrapping a probabilistic distribution around a fundamentally broken cash flow waterfall (which ignores debt, taxes, and mid-cycle hardware obsolescence) yields precise but useless data. The focus must be on structural contract mechanics, not statistical volatility. 

**3. Critical Blind Spots in Prior Reviews**
The prior reviews entirely missed three fatal flaws in the underwriting:

*The Cost of Hardware Failure:* The model budgets $1.1M/yr for total Opex. Meta recently disclosed a 9% annual failure rate for H100s. Assuming Gb300 liquid-cooled hardware is even marginally similar, a 9% failure rate on 540 GPUs implies $2.7M/MW/yr in unbudgeted GPU replacement costs. This single line item triples the real Opex from $1.1M to nearly $3.8M/yr, instantly destroying the $13.9M annual free cash flow projection.

*The Tier III Uptime Delusion:* The model assumes 100% utilization (8760 billed hours) on behind-the-meter natural gas. Remote gas turbines and reciprocating engines do not achieve 99.982% (Tier III) uptime without massive, expensive N+1 redundancy. Even a 2% downtime rate (175 hours/year) not only bleeds $300K in top-line revenue at $3.17/GPU-hr, but more importantly, triggers severe SLA penalties in hyperscaler contracts that could claw back 10-20% of monthly recurring revenue.

*Duration Mismatch & Terminal Value:* The model assigns a 15-year useful life to the $19.2M facility/gas plant, but models only a 5-year GPU contract. At Year 5, when the GB300s are fully depreciated and Vera Rubin (or its successor) dominates, you own an empty shed with a gas turbine in rural North Dakota. Assuming a 30% salvage value for a remote, single-purpose stranded-gas site without a funded IT refresh plan is aggressive to the point of negligence. 

**4. The Bottom Line**
*Realistic IRR:* After correcting for a $3.8M/MW real Opex (inclusive of GPU replacement), a 95% effective utilization rate (factoring gas plant downtime), and zeroing out the facility terminal value, the Year 1-4 cash flow drops to ~$10.4M/MW. Without leverage or tax shields, the **realistic unlevered 5Y IRR for the IaaS model is roughly 2-4%**. With 65% debt at SOFR+300, the levered equity IRR might reach **9-12%**, but only because the debt acts as a fragile accelerant. The 38% Managed AI IRR is fiction.

*Single Biggest Swing Factor:* **Mid-cycle refresh clauses.** Hardware obsolescence outpaces project financing. If the customer demands a Vera Rubin upgrade in Year 3 to maintain the $15M/yr revenue, and the operator must fund that $35M+ CapEx injection, the project NPV instantly goes negative. 

*Is this fundable?* **Yes, but not as a venture/growth equity asset.** This is high-yield infrastructure. Sophisticated capital (e.g., Blackstone, Brookfield) will only fund this if there is a 5-year, ironclad, take-or-pay contract from an investment-grade counterparty (Microsoft, Amazon) that explicitly passes through hardware replacement costs and caps SLA downtime penalties. It is entirely un-fundable as a speculative, build-to-suit merchant deployment.

**5. Highest-Leverage Forward Question**
To definitively underwrite this, the analyst must secure the standard contract template and answer one compound question: **"In the event of a GPU failure or a mid-cycle architectural shift (e.g., Vera Rubin), who bears the capital cost of the hardware replacement, and what are the specific cash-penalty thresholds for SLA breaches caused by behind-the-meter gas downtime?"** 

If the operator holds the bag on hardware risk and uptime guarantees, this is a pass. If the hyperscaler absorbs it, we can price the debt and proceed.