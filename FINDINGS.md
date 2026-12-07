# Sleep & State Policy: first-pass findings (Dec 6, 2026)

## Data built
- **BRFSS** 2013, 2014, 2016, 2018, 2020, 2022 (2.64M adults; sleep question absent 2015/17/19/21/23/24).
  `data/processed/brfss_state_year.csv`: raw and demographically adjusted short-sleep (<7h) rates by state-year,
  plus subgroup rates (wage employees, low-income wage employees, retirees, Black, White, parents).
  Adjustment: weighted linear probability model, state-year fixed effects, controls for age, sex, race, education, income, employment.
- **Policy panel** `data/processed/policy_panel.csv`: Medicaid expansion, paid sick leave, paid family leave, right-to-work, minimum wage
  (Vaghul & Zipperer v1.4.0), and a 0–4 labor-protection index. Effective dates are hand-coded and need verification against KFF / A Better Balance / NCSL before publishing.
- **LegiScan**: 767 state sessions, 2011–2023, 1.27M non-resolution bills. `data/processed/sleep_bills.csv`: 1,104 bills explicitly about sleep (133 enacted).
- **CSPP** (CRAN csppData 0.2.61): weak after 2014; used only for background.
- **MIT Election Lab** presidential returns: 2020 Republican two-party share.

## Finding 1: labor protections track better worker sleep
Within-state (state + year fixed effects), each additional labor protection is associated with:
| Group | Change (pts) | Permutation p |
|---|---|---|
| All adults | -0.65 | <0.001 |
| Wage employees | -0.84 | <0.001 |
| Low-income wage employees | -1.06 | 0.02 |
| Retirees (placebo) | -0.40 | 0.07 (n.s.) |
- The result survives Census-division × year fixed effects (wage employees -0.70, permutation p = 0.024).
- Paid sick leave alone: wage employees -1.46 pts (p = 0.004); retirees -0.35 (n.s.).
- **Caveats:**
  - Short sleep was already falling 1–2 waves before adoption (pre-trend), and the effect disappears with state-specific linear trends.
  - So this is association and divergence, not proof that the laws caused it.

## Finding 2: worker sleep diverged by state labor regime
Adjusted short sleep among wage employees, 2013 → 2022:
- No-protection states (18, mostly South and Plains): 33.0% → 36.4% (+3.4 pts)
- Strong-protection states (14): 34.5% → 35.1% (+0.6 pts)
- Retirees: +2.3 vs +1.4, so the gap is about 3× larger for workers.

## Finding 3: politics
- **Level:** state short-sleep level is unrelated to 2020 Republican share (r = -0.04).
- **Change:** the 2013 → 2022 change in worker short sleep correlates with Republican share (r = +0.46).
- **Slope:** the slope of short sleep on Republican share flipped from negative (2013) to positive (2020–22).

## Finding 4: what legislatures do about sleep
1,104 bills explicitly about sleep. Per 10,000 bills introduced:
- **Work hours and fatigue** (nurse mandatory overtime, staffing, hours of service): Blue 3.9, Purple 2.1, Red 1.1.
- **Daylight saving time:** Red 6.2, Blue 2.7. Red states enacted 12 of the 20 DST laws, mostly contingent on Congress.
  DST bill introductions spiked in 2019 (74), 2021 (62) and 2023 (56).
- **Enactment rates:**
  - Sleep-health licensing (e.g., polysomnography): 28%
  - Infant safe sleep: 20%
  - School start times: 11%
  - Work hours: 10%
  - DST: 6%
- **Framing:** blue states treat sleep as a labor and health issue; red states treat it as a clock-time issue.

## Deep dive (scripts/deep_dive.py, scripts/curate_enacted.py)
1. **State drivers** (`out/state_change_workers.csv`)
   - Worker short-sleep change from 2013–14 to 2018/2022 correlates r = -0.49 with the 2022 labor index.
   - Biggest improvements: MA -1.6, MN -0.6, WA -0.5, CT -0.4.
   - Biggest worsening: SD +6.9, TN +6.4, KS +5.4, WY +5.3, WV +5.2, LA +4.3.
   - Leave-one-state-out: the coefficient stays between -0.78 and -0.96, so no single state drives it.
2. **Which workers** (`out/worker_subgroups.csv`), labor-index coefficient among wage employees:
   - Uninsured: -2.29 (se 0.63)
   - Hispanic: -1.56
   - Men: -1.12 vs women -0.63
   - No college degree: -1.02 vs college grads -0.52
   - Low income: -1.05
   - Black workers: -0.33 (se 0.54), no divergence. Consistent with lectures: Black Americans' sleep gaps are tied to stress and discrimination, which labor laws don't address.
3. **Severity (≤5 h)**
   - Wage employees: -0.50 (se 0.13)
   - Retirees: -0.11 (n.s.), with no divergence (none +0.9 vs strong +0.9). The placebo holds even more clearly for severe sleep loss.
   - Mean hours: no-protection states' workers lost 3.9 min/night vs 1.8 min.
4. **2020 robustness**
   - Coefficient: -0.79 dropping 2020; -0.52 (se 0.22) dropping 2020 and 2022.
   - The divergence already shows by 2018: none +2.1 vs strong +0.6 since 2013. So it isn't just COVID.
5. **Enacted sleep laws curated** (`out/enacted_sleep_bills_curated.csv`): 101 confirmed unique laws (16 false matches, 14 companion duplicates removed).
   - Work-hour laws that **protect** workers (nurse mandatory-overtime bans, staffing plans, farmworker rights): Blue 15, Purple 1, Red 0.
   - Work-hour laws that **loosen** limits (hours-of-service exemptions for trucking and agriculture, youth hours): Blue 0, Purple 3, Red 2.
   - DST: 18 laws, mostly "permanent DST if Congress allows." The AASM recommends permanent *standard* time, so most of this legislation runs against sleep-science advice.

## To verify before publishing
- Policy effective dates.
- Interviewing-mode and COVID effects on BRFSS 2020: short sleep dipped to 32.4%, most in strong-protection states (possibly remote work).
- Hand-review all 133 enacted sleep bills.

## Enacted bills by topic (scripts/fetch_subjects.py, classify_topics.py, topic_analysis.py)
- Labels: 18 states tag bills with subjects (LegiScan JSON); tags mapped to 17 topics; TF-IDF + logistic regression trained on 27.5k tagged bills; applied to all 261,372 enacted bills. Leave-states-out accuracy 65%; Labor F1 0.68; spot check 19/25 Labor correct.
- Mix by lean (avg state share): Taxes & budget Red 14.4% vs Blue 8.9%; Labor Blue 3.5 vs Red 2.2; Housing 3.7 vs 2.0; Families 6.0 vs 4.2; Health 10.5 vs 8.6.
- Cross-section: labor share vs worker short-sleep change r = -0.32 (p = 0.02), but gone after controlling for 2020 vote or the labor index (p > 0.3).
- Within-state TWFE: no topic share predicts sleep (1/17 significant, transportation, = chance).
- Takeaway: topic mix is a good descriptive figure, not evidence about sleep. Note: per-10k sleep-bill rates and divergence numbers were recomputed for the chart page (none +3.2 vs strong +1.5 pts; DST Red 4.9 vs Blue 1.7; work hours Blue 4.2 vs Red 1.2) — use these.
