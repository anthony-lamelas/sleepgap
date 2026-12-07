"""Cross-reference topic mix of enacted bills with BRFSS short sleep.
(a) topic mix by partisan lean; (b) within-state TWFE: share of enacted bills in topic (prior 2 yrs) -> adj short sleep,
workers vs retirees placebo, permutation p; (c) cross-section: avg topic share vs 2013-14 -> 2018/22 worker change."""
import os, numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
rng = np.random.default_rng(0)
e = pd.read_parquet('data/processed/enacted_topics.parquet')
v = pd.read_csv('data/processed/pres_vote.csv'); rep = v[v.eyear == 2020].set_index('state').rep2
lean = pd.cut(rep, [0, 45, 55, 100], labels=['Blue', 'Purple', 'Red']).astype(str)
e['lean'] = e.state.map(lean)
TOP = sorted(e.topic.unique())

ss = e.groupby(['state', 'topic']).size().unstack(fill_value=0); ss = ss.div(ss.sum(1), axis=0) * 100
mix = ss.groupby(ss.index.map(lean)).mean().T.round(2); mix.to_csv('out/topic_mix_by_lean.csv'); print(mix)

if not os.path.exists('data/processed/cells_adj.csv'):
    ind = pd.read_parquet('data/processed/brfss_individual.parquet')
    coef = pd.read_csv('out/brfss_individual_coefs.csv', index_col=0).iloc[:, 0]
    cc = ind.dropna(subset=['age5', 'female', 'race', 'educ', 'employ']).copy()
    X = pd.get_dummies(cc[['race', 'educ', 'income', 'employ']], drop_first=True, dtype=float)
    X = pd.concat([X, pd.get_dummies(cc['age5'].astype(int), prefix='age', drop_first=True, dtype=float), cc[['female']]], axis=1)[coef.index]
    xb = X.values @ coef.values; natm = np.average(X.values, axis=0, weights=cc.w) @ coef.values
    cc['y'] = (cc.short - xb + natm) * 100; cc['wy'] = cc.y * cc.w
    out = []
    for g, emp in [('workers', 'Wage employee'), ('retirees', 'Retired')]:
        t = cc[cc.employ == emp].groupby(['state', 'year']).agg(wy=('wy', 'sum'), w=('w', 'sum'), n=('y', 'size')).reset_index()
        t['y'] = t.wy / t.w; t['group'] = g; out.append(t[['state', 'year', 'group', 'y', 'n']])
    pd.concat(out).to_csv('data/processed/cells_adj.csv', index=False)
cells = pd.read_csv('data/processed/cells_adj.csv')

rows = []
for Y in [2013, 2014, 2016, 2018, 2020, 2022]:
    w = e[e.year_start.between(Y - 2, Y - 1)]
    t = w.groupby(['state', 'topic']).size().unstack(fill_value=0).reindex(columns=TOP, fill_value=0)
    t = t.div(t.sum(1), axis=0) * 100; t['year'] = Y; t['n_enacted'] = w.groupby('state').size(); rows.append(t.reset_index())
sh = pd.concat(rows)

def fwl(c, xcol):
    F = pd.concat([pd.get_dummies(c.state, dtype=float), pd.get_dummies(c.year, dtype=float, drop_first=True)], axis=1).values
    w = c.n.values.astype(float); sw = np.sqrt(w)
    r = lambda a: a - F @ np.linalg.lstsq(F * sw[:, None], a * sw, rcond=None)[0]
    ry, rx = r(c.y.values), r(c[xcol].values.astype(float)); b = np.sum(w * rx * ry) / np.sum(w * rx * rx)
    G = pd.Series(w * rx * (ry - b * rx)).groupby(c.state.values).sum().values
    se = np.sqrt(len(G) / (len(G) - 1) * np.sum(G ** 2)) / np.sum(w * rx * rx)
    return b, se, ry, rx, w

res = []
for g in ['workers', 'retirees']:
    c = cells[cells.group == g].merge(sh, on=['state', 'year']).dropna()
    for tp in TOP:
        b, se, ry, rx, w = fwl(c, tp)
        states = c.state.values; yrs = c.year.values; us = np.unique(states)
        px = dict(zip(zip(states, yrs), rx)); perm = []
        for _ in range(300):
            mp = dict(zip(us, rng.permutation(us)))
            rxp = np.array([px.get((mp[s], y), 0.0) for s, y in zip(states, yrs)])
            perm.append(np.sum(w * rxp * ry) / max(np.sum(w * rxp * rxp), 1e-9))
        p = (np.sum(np.abs(perm) >= abs(b)) + 1) / 301
        res.append(dict(group=g, topic=tp, coef_per10pts=round(b * 10, 2), se=round(se * 10, 2), perm_p=round(p, 3)))
R = pd.DataFrame(res).pivot(index='topic', columns='group', values=['coef_per10pts', 'se', 'perm_p'])
R.columns = [f'{a}_{b}' for a, b in R.columns]; R.to_csv('out/topic_twfe.csv'); print(R.sort_values('coef_per10pts_workers'))

ch = pd.read_csv('out/state_change_workers.csv').set_index('state')
xs = pd.DataFrame({tp: [ss[tp].corr(ch.change)] for tp in TOP}).T.rename(columns={0: 'r_with_worker_change'})
xs['r_with_rep_share'] = [ss[tp].corr(rep) for tp in TOP]
xs.round(2).to_csv('out/topic_xsec.csv'); print(xs.round(2).sort_values('r_with_worker_change'))

print(e[e.topic == 'Labor & employment'].sample(25, random_state=1)[['state', 'year_start', 'title']].to_string(max_colwidth=90))
