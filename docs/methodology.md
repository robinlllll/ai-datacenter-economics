# Methodology — How to reproduce the analysis

This document walks through the exact steps to reproduce the entire pipeline from sell-side deck to investment-grade conclusion. The point is not to take our numbers on faith — it's to give you a template for any AI infra pitch deck you encounter.

## Stage 0 — Prerequisites

- Python 3.10+ (standard library only — no installs needed for the models)
- `curl` (for SEC EDGAR fetches)
- API keys for the 4 external AI providers (optional — Stage 2 still works with just the 3 Claude sub-agent reviews already in `docs/ai-reviews/` if you only have one provider)
- A modern browser (for the dashboard)

## Stage 1 — Sell-side teardown

**Input:** Any AI infrastructure pitch deck or sell-side report.

**Output:** A single explicit-assumptions document (see `docs/assumptions.md` as template) covering:

1. **Capex** — every line item disclosed, with $/MW
2. **Opex** — what's actually included, what's excluded
3. **Revenue** — base rate, premium structure, contract length
4. **Implicit assumptions** — make these explicit:
   - Utilization (slide implies 100% if hours not stated)
   - Price decay (sell-side usually says 0%)
   - Customer credit (usually assumed AAA)
   - Tax (usually pre-tax)
   - Leverage (usually all-equity)
   - GPU failure cost (usually omitted entirely)
   - Mid-cycle refresh (usually omitted)

**Tip:** Anything in a sell-side deck that's NOT explicitly stated is an assumption that's almost always optimistic.

## Stage 2 — Multi-AI external review

**Input:** Your assumptions document from Stage 1.

**Output:** 4-7 independent reviews (≥600 words each).

### Sample script (pseudo-code; adapt to your stack)

```python
import os
import threading

PROMPT = open("docs/assumptions.md").read()
OUTPUTS = {}

def call_gemini():
    from google import genai
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    resp = client.models.generate_content(
        model="gemini-3.1-pro-preview",
        contents=PROMPT,
    )
    OUTPUTS["gemini"] = resp.text

def call_gpt():
    from openai import OpenAI
    client = OpenAI()  # uses OPENAI_API_KEY
    resp = client.chat.completions.create(
        model="gpt-5.5",
        messages=[{"role": "user", "content": PROMPT}],
        max_completion_tokens=8000,
    )
    OUTPUTS["gpt"] = resp.choices[0].message.content

def call_grok():
    from openai import OpenAI
    client = OpenAI(api_key=os.environ["XAI_API_KEY"], base_url="https://api.x.ai/v1")
    resp = client.chat.completions.create(
        model="grok-4.20-0309-reasoning",
        messages=[{"role": "user", "content": PROMPT}],
        max_tokens=8000,
    )
    OUTPUTS["grok"] = resp.choices[0].message.content

def call_deepseek():
    from openai import OpenAI
    client = OpenAI(
        api_key=os.environ["DEEPSEEK_API_KEY"],
        base_url="https://api.deepseek.com",
    )
    resp = client.chat.completions.create(
        model="deepseek-v4-pro",
        messages=[{"role": "user", "content": PROMPT}],
        max_tokens=8000,
    )
    OUTPUTS["deepseek"] = resp.choices[0].message.content

threads = [threading.Thread(target=fn) for fn in [call_gemini, call_gpt, call_grok, call_deepseek]]
[t.start() for t in threads]
[t.join() for t in threads]

for name, text in OUTPUTS.items():
    open(f"docs/ai-reviews/{name}.md", "w").write(text)
```

**Cost:** ~$0.12 USD total per full review pass (~$0.07 GPT-5.5, rest minor).

### Reading the outputs

When you have the 4 reviews, scan for:

1. **Convergent findings (3+ agree)** — these are highest-confidence insights
2. **Divergent findings (1 unique angle)** — these reveal blind spots; preserve them
3. **One unanimous action item** — when all AIs converge on the same next step, that's the highest-leverage research direction

In our case, all 7 (3 Claude + 4 external) independently said: **"Get real signed contract terms."** That convergence is the load-bearing signal.

## Stage 3 — SEC 10-K cross-validation

**Input:** A public-market analog company (CoreWeave for neoclouds; you'd substitute Equinix/DLR for traditional colos, or hyperscalers for self-build models).

**Output:** Per-MW reverse-engineered economics.

### Fetching SEC filings

```bash
# 1. Find the CIK (Central Index Key)
# Browse: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=CRWV&type=10-K

# 2. Fetch the 10-K (with proper User-Agent)
curl -s -A "Your Name your@email.com" -L \
  "https://www.sec.gov/Archives/edgar/data/1769628/000176962826000104/crwv-20251231.htm" \
  -o crwv_10k.html

# 3. Strip HTML to plain text
python -c "
from html.parser import HTMLParser
class T(HTMLParser):
    def __init__(self): super().__init__(); self.text=[]; self.skip=False
    def handle_starttag(self,t,a): self.skip = t in ('script','style')
    def handle_endtag(self,t): self.skip = False if t in ('script','style') else self.skip
    def handle_data(self,d):
        if not self.skip: self.text.append(d)
import re
p = T(); p.feed(open('crwv_10k.html', encoding='utf-8').read())
open('crwv_10k.txt', 'w', encoding='utf-8').write(re.sub(r'\s+', ' ', ' '.join(p.text)))
"
```

### Key data points to extract

For any neocloud / data-center company:

| Data point | Where to look in 10-K |
|------------|----------------------|
| Total Revenue | Income Statement |
| Cost of Revenue breakdown | Notes — Cost of Revenue / Operating Expenses |
| Active MW deployed | MD&A or Business Overview |
| Contracted MW (total) | MD&A or Business Overview |
| Remaining Performance Obligations (RPO) | Notes — Revenue |
| Deferred Revenue | Balance Sheet + Notes |
| Property, Plant & Equipment breakdown | Notes — PP&E |
| Tech equipment / GPU asset balance | Notes — PP&E (separate line) |
| Useful life policy | Notes — Significant Accounting Policies |
| Customer concentration | Notes — Concentration of Risk |
| Debt facilities | Notes — Debt |
| Geographic / segment revenue | Notes — Segment |

### Reverse-engineering per-MW economics

```
Revenue / MW / yr = Total Revenue / Average Operating MW
                  = (Total Revenue) / ((MW_BoY + MW_EoY) / 2)

Capex / MW = (Total PP&E placed-in-service - prior period) / Net MW added

Implied $/GPU-hour = Revenue per MW per year / (GPUs per MW × 8760 hours × utilization)
```

For GB300 NVL72: ~540 GPUs / MW (7-8 racks × 72 GPUs/rack at 130-140 kW/rack).

## Stage 4 — Synthesize per-MW IRR model

Use `models/dc_irr_model_v2.py` as your starting point. Edit the `SCENARIOS` dict to reflect:

1. **Bull case** — sell-side deck literal
2. **Base case** — 4-AI consensus adjustments
3. **Bear case** — public-company implied (from Stage 3)

Run:
```bash
python models/dc_irr_model_v2.py                 # all scenarios
python models/dc_irr_model_v2.py --montecarlo    # add Monte Carlo
```

## Stage 5 — Interactive sensitivity

Open `dashboard/index.html` in any browser. Use the sliders to:

1. Confirm the headline numbers from your Python model
2. Find the breakeven point on the variable that matters most
3. Save your scenarios to localStorage / export to JSON for sharing

## Stage 6 — Investment write-up

Combine the four artifacts:
- Sell-side deck (with assumptions made explicit)
- 4-AI review consensus + unique findings
- SEC 10-K reality check
- Per-MW IRR sensitivity

Into a research note for an audience that hasn't seen any of the work. The note should:

1. State the headline conclusion in <50 words
2. Walk the reader through the methodology so they can audit
3. Show convergent vs divergent AI findings
4. Compare 3 columns: sell-side / 4-AI consensus / SEC reality
5. End with concrete portfolio implications

## Why this pipeline matters

The traditional sell-side report is a single perspective with hidden bias. This pipeline **forces every assumption to be challenged from independent vantage points**, then **anchored to public-market truth**. The IRR you end up with is testable, auditable, and resistant to single-source bias.

In our test case (Crusoe), the headline "38% IRR" became "5-10% net to LP" once the methodology ran. That's not because Crusoe was lying — it's because every sell-side deck shows the best-case combination of assumptions, and only systematic challenge surfaces the realistic distribution.
