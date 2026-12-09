# SleepGap

**Does state policy affect sleep?** SleepGap matches a decade of CDC sleep surveys (2.64 million adults, 2013–2022) with each state's labor laws and 1.27 million state bills.

From 2013–14 to 2022, short sleep (under 7 hours) among wage workers rose 3.2 percentage points in states with no labor protections and 1.5 points in states with the most. That is an association, not proof of cause. See [FINDINGS.md](FINDINGS.md) for the full results and caveats.

Built for NYU CAMS-UA 170, *While You Were Sleeping* (Fall 2026).

## The site
`site/` is a React app (Vite) plus one Python serverless function for the chat:

| Page | What it shows |
|---|---|
| Home | the question and the headline result |
| Findings | the charts, one long page |
| Methodology | data sources, steps, limits |
| Glossary | every term, searchable |
| Sources | data sets and research cited |
| Chat | ask questions of the data (Claude + read-only tools over `site/api/_data`) |

Layout: `site/src/pages` (one file per page), `site/src/components`, `site/src/lib/charts.js` (the SVG chart kit), `site/src/data/charts.json` (chart data), `site/api` (chat function and its data).

Run it locally (Node 18+ and Python 3.11+):
```bash
uv venv && uv pip install -r site/requirements.txt
cd site && npm install
npm run dev        # site on http://localhost:5173, chat API on :8000
```
For the chat, put `ANTHROPIC_API_KEY=...` in the project's `.env` (git-ignored) or export it. Without a key the chat replies that it's switched off.

Tests (also run by GitHub Actions on every push and pull request):
```bash
cd site && npm test && npm run build              # React pages, charts, chat UI
.venv/bin/python -m unittest discover -s tests    # chat API and data tools
```

### Deploying (Vercel)
Set the project root to `site/` (Vercel detects Vite; `vercel.json` sets the build and the chat function). Environment variables:
- `ANTHROPIC_API_KEY` (required for chat)
- `KV_REST_API_URL` + `KV_REST_API_TOKEN` (Upstash Redis, which enforces the shared 300 questions/day cap)
- `CHAT_DAILY_CAP` (optional, default 300)

The chat never stores conversations.

## Reproducing the analysis
Raw data isn't in this repo because of size. To rebuild it:
1. `scripts/fetch_brfss.py` downloads CDC BRFSS 2013–2022.
2. `scripts/fetch_legiscan.py` and `scripts/fetch_subjects.py` download LegiScan datasets (they need `LEGISCAN_API_KEY` in your environment).
3. `scripts/build_policy_panel.py` builds the state × year labor-law panel.
4. `scripts/build_brfss.py`, `analyze_policy.py`, `inference.py`, `robust_policy.py` and `pretrend.py` run the main analysis.
5. `scripts/sleep_bills.py`, `curate_enacted.py`, `classify_topics.py` and `topic_analysis.py` handle the bills.
6. `scripts/build_semantic.py` and `scripts/build_glossary.py` build the chat's data tables and the glossary (`site/api/_data/glossary.json`, which the Glossary page also reads).

Results land in `out/`.

## Data sources
CDC BRFSS · LegiScan · Vaghul & Zipperer minimum wage data · MIT Election Data and Science Lab · KFF · A Better Balance · NCSL · Correlates of State Policy. Full citations are on the site's Sources page.

## License
Code is released under the [Apache License 2.0](LICENSE). The data belongs to its original publishers.
