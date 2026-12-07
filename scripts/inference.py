import pandas as pd, numpy as np, statsmodels.api as sm, warnings; warnings.filterwarnings('ignore')
rng = np.random.default_rng(42)
sy = pd.read_csv('data/processed/brfss_state_year.csv'); p = pd.read_csv('data/processed/policy_panel.csv')
d = sy.merge(p, on=['state','year']).sort_values(['state','year']).reset_index(drop=True)
for c in [c for c in d if c.startswith('adj_') or c.startswith('short_')]: d[c] = d[c]*100
DIV = dict(CT=1,ME=1,MA=1,NH=1,RI=1,VT=1,NJ=2,NY=2,PA=2,IL=3,IN=3,MI=3,OH=3,WI=3,IA=4,KS=4,MN=4,MO=4,NE=4,ND=4,SD=4,DE=5,DC=5,FL=5,GA=5,MD=5,NC=5,SC=5,VA=5,WV=5,AL=6,KY=6,MS=6,TN=6,AR=7,LA=7,OK=7,TX=7,AZ=8,CO=8,ID=8,MT=8,NV=8,NM=8,UT=8,WY=8,AK=9,CA=9,HI=9,OR=9,WA=9)
d['div'] = d.state.map(DIV)
def fe_matrix(data, kind):
    parts = [pd.get_dummies(data.state, dtype=float)]
    if kind == 'twfe': parts.append(pd.get_dummies(data.year, dtype=float, drop_first=True))
    if kind == 'divyear': parts.append(pd.get_dummies(data['div'].astype(str)+'_'+data.year.astype(str), dtype=float, drop_first=True))
    return pd.concat(parts, axis=1).values
def resid(v, F, w):
    sw = np.sqrt(w); b = np.linalg.lstsq(F*sw[:,None], v*sw, rcond=None)[0]; return v - F@b
def coef(y, x, F, w):
    ry, rx = resid(y, F, w), resid(x, F, w); return np.sum(w*rx*ry)/np.sum(w*rx*rx), ry, rx
def cluster_se(ry, rx, w, groups, b):
    e = ry - b*rx; G = pd.Series(w*rx*e).groupby(groups).sum().values; n_g = len(G)
    V = (n_g/(n_g-1)) * np.sum(G**2) / np.sum(w*rx*rx)**2; return np.sqrt(V)
states = d.state.unique()
paths = {pl: d.pivot(index='state', columns='year', values=pl) for pl in ['paid_sick','paid_family','mw_above_fed','labor_index','medicaid_exp']}
def run(o, pl, kind, nperm=1000, data=d):
    dd = data.dropna(subset=[o]).reset_index(drop=True); F = fe_matrix(dd, kind); w = dd.n.values.astype(float); y = dd[o].values
    b, ry, rx = coef(y, dd[pl].values.astype(float), F, w); se = cluster_se(ry, rx, w, dd.state.values, b)
    # randomization inference: reassign whole policy paths across states
    P = paths[pl]; null = []
    for _ in range(nperm):
        perm = dict(zip(states, rng.permutation(states)))
        xp = np.array([P.loc[perm[s], yr] for s, yr in zip(dd.state, dd.year)], dtype=float)
        null.append(coef(y, xp, F, w)[0])
    ri_p = np.mean(np.abs(null) >= abs(b))
    return b, se, ri_p
rows = []
for pl in ['paid_sick','paid_family','mw_above_fed','labor_index','medicaid_exp']:
    for kind in ['twfe','divyear']:
        for o in ['short_adj','adj_wage','adj_lowinc_wage','adj_retired']:
            b, se, rip = run(o, pl, kind, nperm=500)
            rows.append(dict(policy=pl, fe=kind, outcome=o, coef=round(b,2), se=round(se,2), p_cluster=round(2*(1-__import__('scipy').stats.t.cdf(abs(b/se), 50)),3), p_permutation=rip))
r = pd.DataFrame(rows); r.to_csv('out/policy_inference.csv', index=False); print(r.to_string())
