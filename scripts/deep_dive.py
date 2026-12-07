"""Deep-dive: (1) state drivers + leave-one-out, (2) worker subgroups, (3) very short sleep, (4) 2020 robustness."""
import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
ind = pd.read_parquet('data/processed/brfss_individual.parquet')
coef = pd.read_csv('out/brfss_individual_coefs.csv', index_col=0).iloc[:,0]
p = pd.read_csv('data/processed/policy_panel.csv')
cc = ind.dropna(subset=['age5','female','race','educ','employ']).copy()
X = pd.get_dummies(cc[['race','educ','income','employ']], drop_first=True, dtype=float)
X = pd.concat([X, pd.get_dummies(cc['age5'].astype(int), prefix='age', drop_first=True, dtype=float), cc[['female']]], axis=1)[coef.index]
xb = X.values @ coef.values; natm = np.average(X.values, axis=0, weights=cc.w) @ coef.values
cc['adj'] = (cc.short - xb + natm) * 100
cc['vshort'] = cc.very_short * 100
W = cc[cc.employ == 'Wage employee'].copy()
li22 = p[p.year==2022].set_index('state').labor_index
grp = pd.cut(li22, [-1,0,1,2,4], labels=['none','1','2','strong'])
def cells(df, col):
    g = df.groupby(['state','year']); 
    return pd.DataFrame({'y': g.apply(lambda x: np.average(x[col], weights=x.w), include_groups=False), 'n': g.size()}).reset_index()
def twfe(c, pol='labor_index', drop_years=()):
    c = c.merge(p, on=['state','year']); c = c[~c.year.isin(drop_years)]
    F = pd.concat([pd.get_dummies(c.state, dtype=float), pd.get_dummies(c.year, dtype=float, drop_first=True)], axis=1).values
    w = c.n.values.astype(float); sw = np.sqrt(w)
    r = lambda v: v - F @ np.linalg.lstsq(F*sw[:,None], v*sw, rcond=None)[0]
    ry, rx = r(c.y.values), r(c[pol].values.astype(float)); b = np.sum(w*rx*ry)/np.sum(w*rx*rx)
    e = ry - b*rx; G = pd.Series(w*rx*e).groupby(c.state.values).sum().values
    se = np.sqrt(len(G)/(len(G)-1)*np.sum(G**2))/np.sum(w*rx*rx); return b, se
def divergence(c, y0=(2013,2014), y1=(2018,2022)):
    c = c.copy(); c['g'] = c.state.map(grp)
    m = lambda yrs, gg: np.average(c[(c.year.isin(yrs))&(c.g==gg)].y, weights=c[(c.year.isin(yrs))&(c.g==gg)].n)
    dn, ds = m(y1,'none')-m(y0,'none'), m(y1,'strong')-m(y0,'strong'); return dn, ds, dn-ds

print('######## (4) 2020 / endpoint robustness — wage employees, adjusted <7h')
cw = cells(W, 'adj')
for nm, dy in [('all waves',()),('drop 2020',(2020,)),('drop 2020+2022',(2020,2022))]:
    b, se = twfe(cw, drop_years=dy); print(f'  labor_index TWFE {nm:16s} {b:+.2f} (se {se:.2f})')
for y0, y1 in [((2013,),(2018,)),((2013,),(2022,)),((2013,2014),(2018,2022)),((2013,2014),(2016,2018)),((2018,),(2022,))]:
    dn, ds, gap = divergence(cw, y0, y1); print(f'  divergence {y0}->{y1}: none {dn:+.1f}  strong {ds:+.1f}  gap {gap:+.1f}')
print('  by-wave averages:', cw.assign(g=cw.state.map(grp)).groupby(['g','year']).apply(lambda x: round(np.average(x.y,weights=x.n),1), include_groups=False).unstack().to_dict('index'))

print('\n######## (1) State drivers: change in worker adj short sleep, early(2013-14) -> late(2018,2022)')
e = cw[cw.year.isin([2013,2014])].groupby('state').apply(lambda x: np.average(x.y,weights=x.n), include_groups=False)
l = cw[cw.year.isin([2018,2022])].groupby('state').apply(lambda x: np.average(x.y,weights=x.n), include_groups=False)
ch = pd.DataFrame({'early':e,'late':l,'change':l-e,'labor22':li22,'grp':grp}).sort_values('change')
ch.round(1).to_csv('out/state_change_workers.csv')
print('  biggest improvements:', ch.head(8)[['change','labor22']].round(1).to_dict('index'))
print('  biggest worsening:  ', ch.tail(8)[['change','labor22']].round(1).to_dict('index'))
print('  corr(change, labor index 2022) =', round(ch[['change','labor22']].corr().iloc[0,1],2))
loo = []
for s in cw.state.unique():
    b,_ = twfe(cw[cw.state!=s]); dn,ds,gap = divergence(cw[cw.state!=s]); loo.append((s,b,gap))
loo = pd.DataFrame(loo, columns=['dropped','coef','gap']).sort_values('coef')
print(f'  leave-one-state-out TWFE coef range: {loo.coef.min():+.2f} ({loo.iloc[0].dropped}) to {loo.coef.max():+.2f} ({loo.iloc[-1].dropped}); divergence gap range {loo.gap.min():+.1f} to {loo.gap.max():+.1f}')

print('\n######## (2) Which workers? (wage employees) labor_index TWFE coef & divergence gap')
lowinc = W.income.isin(['<$15k','$15-25k','$25-35k'])
subs = {'all wage employees':W.index==W.index, 'low income (<$35k)':lowinc, 'income $50k+':W.income=='$50k+', 'Black':W.race=='Black','White':W.race=='White','Hispanic':W.race=='Hispanic',
        'parents (kids at home)':W.children==1, 'no kids at home':W.children==0, 'women':W.female==1, 'men':W.female==0, 'age 18-34':W.age5<=3, 'age 35-54':W.age5.between(4,7),'age 55+':W.age5>=8,
        'no college degree':W.educ!='College grad','college grad':W.educ=='College grad','renters':W.renter==1,'uninsured':W.uninsured==1}
rows=[]
for nm, m in subs.items():
    c = cells(W[m], 'adj'); b, se = twfe(c); dn, ds, gap = divergence(c)
    rows.append(dict(group=nm, N=int(m.sum()), coef=round(b,2), se=round(se,2), chg_none=round(dn,1), chg_strong=round(ds,1), gap=round(gap,1)))
R = pd.DataFrame(rows); R.to_csv('out/worker_subgroups.csv', index=False); print(R.to_string(index=False))

print('\n######## (3) Severity: very short sleep (<=5 h), raw weighted')
for nm, df in [('wage employees',W),('retirees',cc[cc.employ=='Retired']),('all adults',cc)]:
    c = cells(df, 'vshort'); b, se = twfe(c); dn, ds, gap = divergence(c)
    print(f'  {nm:15s} mean {np.average(df.vshort,weights=df.w):.1f}%  labor_index coef {b:+.2f} (se {se:.2f})  change none {dn:+.1f} strong {ds:+.1f} gap {gap:+.1f}')
c = cells(W,'sleep_h'); b,se = twfe(c); dn,ds,gap = divergence(c)
print(f'  wage employees mean hours: labor_index coef {b*60:+.1f} min (se {se*60:.1f}); change none {dn*60:+.1f} min, strong {ds*60:+.1f} min')
