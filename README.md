# AI Data Center Per-MW Unit Economics

**Interactive financial model + research framework for AI data center investments**

Audit any "neocloud" / AI infrastructure pitch by walking your own assumptions through:
- An interactive 10-year IRR/NPV dashboard (no install — open the HTML)
- A Python model with leverage, tax, and Monte Carlo
- A reproducible 4-AI external review pipeline
- SEC 10-K cross-validation (CoreWeave FY2025 case study)

> **TL;DR:** All AI data center sell-side IRRs need ~50% haircut. Real per-MW economics are negative-to-marginal under realistic assumptions; companies make money via leverage + customer pre-pay + valuation premium, not unit economics.

## 🔗 Live links

- 🎮 **Interactive Dashboard:** https://robinlllll.github.io/ai-datacenter-economics/dashboard/
- 📂 **Source on GitHub:** https://github.com/robinlllll/ai-datacenter-economics
- 📖 **Methodology guide:** [docs/methodology.md](docs/methodology.md)
- 📊 **CRWV 10-K extracts:** [data/crwv_10k_extracts.md](data/crwv_10k_extracts.md)

---

## 🎮 Try the dashboard

**Option A — Open locally** (no install, no internet required):
```bash
git clone https://github.com/robinlllll/ai-datacenter-economics.git
cd ai-datacenter-economics
open dashboard/index.html  # macOS
# or just double-click the HTML file
```

**Option B — Live (no clone needed):** https://robinlllll.github.io/ai-datacenter-economics/dashboard/

### What the dashboard does

- **5 preset scenarios**: Bull-IaaS (Crusoe slide literal), Bull-Managed (100% premium), Base (realistic), Bear (CRWV-style), Vera Rubin Shock
- **13 input sliders**: Capex (3 components), revenue, managed premium, utilization, opex, GPU refresh year/cost/boost, residuals, discount rate
- **10 per-year price-change sliders** (Y1-Y10) for non-uniform decay paths
- **Quick decay buttons**: Flat, -5%/yr, -10%/yr, Rubin Shock, Hopper-like
- **Live cash-flow table** with implied $/GPU-hour
- **Sensitivity heatmap** (Y1 Revenue × Avg Decay → 10Y IRR)
- **Save scenarios** to localStorage; export/import as JSON; share via URL

### Key inputs explained

| Input | Default | What it controls |
|-------|---------|------------------|
| GPU Capex | $30M/MW | ~540 GB300 GPUs at ~$55K each |
| DC + Power | $19M/MW | Behind-the-meter gas plant + shell |
| Y1 Revenue | $15M/MW | SemiAnalysis 5Y GB300 contract price (slide) |
| Managed AI Premium | 0-100% | "Crusoe slide claims 100%; reality is 15-35%" |
| Utilization | 100% | "Slide assumes 100%; reality is 78-86%" |
| Annual Opex | $1.1M | "Slide $1.1M; reality $2.0-3.0M (incl GPU failure)" |
| Y1-Y10 Price Path | flat | Per-year decay; default Base scenario shows Vera Rubin Y4-5 shock |
| Refresh Year | 0 (none) | Y5-Y7 mid-cycle GPU upgrade option |
| GPU Residual % | 5% | Y10 salvage value (4-AI consensus 5-13%) |
| DC Shell Residual % | 40% | Powered shell + fiber + permits (GPT-5.5 emphasis) |
| Discount Rate | 10% | NPV input |

---

## 📊 Headline Results (10-year horizon)

| Scenario | Unlevered IRR | After-tax IRR | Levered Equity IRR (65% debt) |
|----------|---------------|---------------|-------------------------------|
| **Bull-IaaS (Crusoe slide literal)** | 20.5% | 17.9% | 46.1% |
| Bull-Managed (100% premium) | 47.6% | 39.8% | n/a |
| **Base (4-AI consensus, GB300)** | **4.8%** | 4.3% | n/a |
| Vera Rubin Shock + Y6 Refresh | -5.3% | -5.3% | n/a |
| Bear (CRWV-style, mixed fleet) | -99.0%* | -99.0%* | n/a |

\* IRR not meaningful when cash flows fail to recover capex.

**Punchline:** Crusoe slide IRR (20%+ even on IaaS-only with 10Y) requires every assumption to hit. Realistic Base case is mid-single-digit. Vera Rubin transition can break it entirely.

---

## 🔬 Methodology

This repo is the deliverable of a 3-stage due diligence pipeline:

```
┌──────────────────────┐    ┌──────────────────────┐    ┌──────────────────────┐
│ Stage 1              │ →  │ Stage 2              │ →  │ Stage 3              │
│ Sell-side teardown   │    │ 7-AI independent     │    │ SEC 10-K validation  │
│ (Crusoe @ Stanford)  │    │ review (3 Claude     │    │ (CoreWeave FY2025)   │
│                      │    │ subagents + 4 ext.)  │    │                      │
└──────────────────────┘    └──────────────────────┘    └──────────────────────┘
```

### Stage 1 — Sell-side teardown
Capture every explicit assumption (capex line items, revenue rates, opex, utilization implied by 8760 hr) AND every implicit one (no decay, no tax, no leverage, no GPU failure cost, AAA counterparty, 100% Day-1 utilization). See `docs/assumptions.md`.

### Stage 2 — 7-AI external review
Send the explicit assumptions doc to 7 independent AI models (no cross-talk):

| Model | Role |
|-------|------|
| Claude Opus 4.7 (subagent #1) | Bear-case skeptic |
| Claude Opus 4.7 (subagent #2) | Quant model auditor |
| Claude Opus 4.7 (subagent #3) | DC operator industry expert |
| Gemini 3.1 Pro Preview | Independent reviewer |
| GPT-5.5 | Independent reviewer |
| Grok 4.20 reasoning | Independent reviewer |
| DeepSeek V4 Pro | Independent reviewer |

**Convergent findings = high confidence; divergent = blind spots.** See `docs/ai-reviews/` for raw outputs. Total external API cost: ~$0.12.

### Stage 3 — SEC 10-K cross-validation
Find a public-market analog (CoreWeave). Reverse-engineer per-MW economics from disclosed totals. If sell-side model is right, public company should match. Where it doesn't, that's the bias.

**CoreWeave FY2025 reality (CIK 1769628, filed 2026-03-02):**
- Revenue: $5.131B (vs Crusoe slide $15M/MW × 605 avg MW = $9.1B implied → only 56% achieved)
- Customer A (Microsoft): 68% of A/R — extreme concentration
- RPO: $60.7B / 5yr WAvg
- $13B+ DDTL debt facilities (GPU-asset-backed)
- $8.2B deferred revenue (customer prepay)
- 6-year GPU useful life (vs 5-year industry standard)

See `data/crwv_10k_extracts.md` for full extract.

---

## 📁 Repo structure

```
ai-datacenter-economics/
├── README.md                          # this file
├── LICENSE                            # MIT
├── dashboard/
│   └── index.html                    # interactive dashboard (no install)
├── models/
│   ├── dc_irr_model.py               # 5Y simple model (legacy)
│   ├── dc_irr_model_v2.py            # 10Y + per-year prices + leverage + tax + Monte Carlo
│   └── crwv_valuation.py             # CRWV company-level valuation
├── docs/
│   ├── assumptions.md                # explicit assumptions doc (1500 words)
│   ├── methodology.md                # how to run the pipeline yourself
│   └── ai-reviews/                   # raw outputs from 4 external AI reviews
│       ├── gemini-3.1-pro.md
│       ├── gpt-5.5.md
│       ├── grok-4.20.md
│       └── deepseek-v4-pro.md
└── data/
    └── crwv_10k_extracts.md          # key data points from CRWV FY2025 10-K
```

---

## 🐍 Running the Python models

```bash
# All preset scenarios with full output
python models/dc_irr_model_v2.py

# Run Monte Carlo on Base scenario (1000 samples)
python models/dc_irr_model_v2.py --montecarlo

# Run a specific scenario
python models/dc_irr_model_v2.py --scenario "Base (4-AI consensus, GB300, no refresh)"

# CRWV company valuation
python models/crwv_valuation.py
```

No external dependencies — pure Python 3 stdlib only.

---

## 🔄 Reproducing the 4-AI review

The external AI review is the load-bearing part of the methodology. To reproduce:

1. Get API keys for: Gemini, OpenAI, xAI (Grok), DeepSeek
2. Set environment variables:
   ```bash
   export GEMINI_API_KEY=...
   export OPENAI_API_KEY=...
   export XAI_API_KEY=...
   export DEEPSEEK_API_KEY=...
   ```
3. Run the review script (sample below; adapt to your stack):
   ```python
   import threading
   prompt = open("docs/assumptions.md").read()
   # ... call each API in parallel with the same prompt
   ```

See `docs/methodology.md` for the full script template.

---

## 🎯 Investment implications

| Asset | Direction | Reasoning |
|-------|-----------|-----------|
| **NVDA** | Long-bias | Every neocloud must keep buying GPUs (replacement + upgrade); 3.1 GW CRWV pipeline alone implies $60-90B incremental GPU demand |
| **CRWV / neoclouds** | Cautious | Estimates priced for execution-perfect; any (a) MSFT renegotiation (b) Vera Rubin pull-in (c) credit tightening = catalyst |
| **Hyperscalers (MSFT/META/GOOG/AMZN)** | Long | Self-build unit economics same-or-worse, but AI revenue internalized |
| **Power upstream (CEG/VST/TLN/GE Vernova/CAT)** | Long | Power is the real bottleneck; switchgear lead-time 60-90 weeks; pricing power underappreciated |

---

## 📚 Sources

- **Crusoe presentation** (Stanford MS&E 435 Class #3, Spring 2026, taught by Apoorv Agrawal of Altimeter; guest: Chase Lochmiller, CEO Crusoe)
- **SemiAnalysis** newsletters: onsite gas deep dive, ClusterMAX rating system, GPU rental index
- **CoreWeave (CRWV) 10-K FY2025** filed 2026-03-02, SEC EDGAR CIK 1769628
- **CoreWeave Master Services Agreements**: Microsoft (2023-02-22), OpenAI (2025-03-07, amended 2025-05-08)
- **NVIDIA roadmap** (public keynotes + supply-chain leaks): GB300, Vera Rubin
- **External AI APIs**: Google AI Studio, OpenAI, xAI, DeepSeek (all paid usage, ~$0.12 total)

---

## ⚠️ Known limitations

1. **5-year GPU life baseline** — CoreWeave uses 6-year; can be adjusted in model
2. **Single-MW unit framework** — doesn't capture company-level economy of scale
3. **Deterministic point estimates** — Monte Carlo addresses this on Base case but isn't run by default for all scenarios
4. **No customer default modeling** — take-or-pay assumed binding; doesn't model Anthropic/OpenAI funding stress
5. **CRWV is asset-light** (leases DCs); Crusoe is vertically integrated — direct comparison has caveats
6. **Tax modeled at 21% federal only** — state tax and MACRS bonus depreciation not detailed

---

## 📜 License

MIT — see `LICENSE`. Use, modify, fork, share. Attribution appreciated, not required.

---

## 🤝 Contributing

PRs welcome, especially:
- Updated CRWV / Nebius / Crusoe data as new filings drop
- More AI models in the review pipeline
- Additional preset scenarios
- Real signed contract data (redact as needed)

---

**Built with:** Python 3 stdlib, vanilla HTML/CSS/JS (no React, no build step), 4 external AI APIs, 1 SEC filing fetch, lots of skepticism.

**Not financial advice.** This is a research framework, not a trade recommendation.
