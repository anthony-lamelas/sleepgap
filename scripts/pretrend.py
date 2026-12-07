import pandas as pd, numpy as np, statsmodels.formula.api as smf, warnings; warnings.filterwarnings('ignore')
sy = pd.read_csv('data/processed/brfss_state_year.csv'); p = pd.read_csv('data/processed/policy_panel.csv')
d = sy.merge(p, on=['state','year']).sort_values(['state','year'])
for c in [c for c in d if c.startswith('adj_') or c.startswith('short_')]: d[c] = d[c]*100
for pl in ['labor_index','paid_sick','mw_above_fed']:
    d[pl+'_lead'] = d.groupby('state')[pl].shift(-1) - d[pl]   # policy change coming at the NEXT survey wave
    d[pl+'_lag_change'] = d[pl] - d.groupby('state')[pl].shift(1)
    print(f'\n## {pl}: does an UPCOMING change predict sleep now? (should be ~0)')
    for o in ['short_adj','adj_wage','adj_lowinc_wage','adj_retired']:
        dd = d.dropna(subset=[o, pl+'_lead'])
        m = smf.wls(f'{o} ~ {pl} + {pl}_lead + C(state) + C(year)', data=dd, weights=dd.n).fit()
        print(f"  {o:16s} current {m.params[pl]:+.2f} (p={m.pvalues[pl]:.3f})   upcoming {m.params[pl+'_lead']:+.2f} (p={m.pvalues[pl+'_lead']:.3f})")
# Event-study for paid sick leave adopters (relative wave)
first = d[d.paid_sick==1].groupby('state').year.min()
waves = [2013,2014,2016,2018,2020,2022]
d['rel'] = d.apply(lambda r: (waves.index(r.year) - waves.index(first[r.state])) if r.state in first.index and first[r.state] in waves else np.nan, axis=1)
adopters = first[first > 2013].index  # adopt inside window (exclude DC, CT always-treated)
d['rel_b'] = d.rel.clip(-3,2)
ev = d[(d.state.isin(adopters)) | (~d.state.isin(first.index))].copy()
ev['rel_b'] = ev.rel_b.fillna(-99)  # never-treated
print('\n## Paid sick leave event study (ref = wave before adoption), adopters:', list(adopters))
for o in ['adj_wage','adj_retired']:
    dd = ev.dropna(subset=[o]); dd['rb'] = dd.rel_b.astype(int).astype(str).replace({'-99':'never'})
    m = smf.wls(f"{o} ~ C(rb, Treatment('-1')) + C(state) + C(year)", data=dd, weights=dd.n).fit(cov_type='cluster', cov_kwds={'groups': dd.state})
    ks = [k for k in m.params.index if 'rb' in k and 'never' not in k]
    print(' ', o, ' | '.join(f"{k.split('[T.')[1][:-1]}: {m.params[k]:+.2f}({m.bse[k]:.2f})" for k in ks))
