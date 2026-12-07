import pandas as pd, numpy as np, statsmodels.formula.api as smf
sy = pd.read_csv('data/processed/brfss_state_year.csv'); p = pd.read_csv('data/processed/policy_panel.csv')
d = sy.merge(p, on=['state','year'])
for c in [c for c in d if c.startswith('adj_') or c.startswith('short_')]: d[c] = d[c]*100
outs = ['short_raw','short_adj','adj_lowinc_wage','adj_wage','adj_lowinc','adj_highinc','adj_retired','adj_black','adj_white','adj_parents']
pols = ['medicaid_exp','paid_sick','paid_family','right_to_work','mw_above_fed','labor_index']
def fit(f, data):
    m = smf.wls(f, data=data.dropna(subset=[f.split('~')[0].strip()]), weights=data.dropna(subset=[f.split('~')[0].strip()]).n).fit(cov_type='cluster', cov_kwds={'groups': data.dropna(subset=[f.split('~')[0].strip()]).state})
    return m
print('=== CROSS-STATE (year FE only): coefficient in percentage points [p]')
res = {}
for o in outs:
    res[o] = {pl: (lambda m: f"{m.params[pl]:+.2f} [{m.pvalues[pl]:.2f}]")(fit(f'{o} ~ {pl} + C(year)', d)) for pl in pols}
print(pd.DataFrame(res).T.to_string())
print('\n=== WITHIN-STATE (state + year FE): coefficient pp [p]')
res = {}
for o in outs:
    res[o] = {pl: (lambda m: f"{m.params[pl]:+.2f} [{m.pvalues[pl]:.2f}]")(fit(f'{o} ~ {pl} + C(state) + C(year)', d)) for pl in pols}
print(pd.DataFrame(res).T.to_string())
