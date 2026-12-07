# SleepGap

**Does state policy affect sleep?** SleepGap matches a decade of CDC sleep surveys (2.64 million adults, 2013–2022) with each state's labor laws and 1.27 million state bills.

From 2013–14 to 2022, short sleep (under 7 hours) among wage workers rose 3.2 percentage points in states with no labor protections and 1.5 points in states with the most. That is an association, not proof of cause. See [FINDINGS.md](FINDINGS.md) for the full results and caveats.

Built for NYU CAMS-UA 170, *While You Were Sleeping* (Fall 2026).

## The site
`site/` is a static website plus one serverless function:

| Page | What it shows |
|---|---|
| Home | the question and the headline result |
| Findings | the charts, one long page |
| Methodology | data sources, steps, limits |
| Glossary | every term, searchable |
| Sources | data sets and research cited |
| Chat | ask questions of the data (Claude + read-only tools over `site/api/_data`) |

Run it locally:
```bash
uv venv && uv pip install -r site/requirements.txt
export ANTHROPIC_API_KEY=...       # optional; the chat stays off without it
.venv/bin/python site/dev_server.py   # http://localhost:8000
```
All pages except Chat also work opened straight from disk.

### Deploying (Vercel)
Set the project root to `site/`. Environment variables:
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
6. `scripts/build_semantic.py` and `scripts/build_glossary.py` build the site's data tables and glossary.

Results land in `out/`.

## Data sources
CDC BRFSS · LegiScan · Vaghul & Zipperer minimum wage data · MIT Election Data and Science Lab · KFF · A Better Balance · NCSL · Correlates of State Policy. Full citations are on the site's Sources page.

## License
Code is released under the [Apache License 2.0](LICENSE). The data belongs to its original publishers.
