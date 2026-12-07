"""Harmonize BRFSS 2013-2022 sleep years -> individual file + state-year raw & adjusted short-sleep rates."""
import pandas as pd, numpy as np
FIPS = {1:'AL',2:'AK',4:'AZ',5:'AR',6:'CA',8:'CO',9:'CT',10:'DE',11:'DC',12:'FL',13:'GA',15:'HI',16:'ID',17:'IL',18:'IN',19:'IA',20:'KS',21:'KY',22:'LA',23:'ME',24:'MD',25:'MA',26:'MI',27:'MN',28:'MS',29:'MO',30:'MT',31:'NE',32:'NV',33:'NH',34:'NJ',35:'NM',36:'NY',37:'NC',38:'ND',39:'OH',40:'OK',41:'OR',42:'PA',44:'RI',45:'SC',46:'SD',47:'TN',48:'TX',49:'UT',50:'VT',51:'VA',53:'WA',54:'WV',55:'WI',56:'WY'}
rows = []
for y in [2013,2014,2016,2018,2020,2022]:
    d = pd.read_parquet(f'data/processed/brfss_{y}.parquet')
    o = pd.DataFrame({'year': y, 'state': d['_STATE'].map(FIPS), 'w': d['_LLCPWT']})
    s = d['SLEPTIM1']; o['sleep_h'] = s.where(s.between(1, 24))
    o['short'] = (o.sleep_h < 7).astype(float).where(o.sleep_h.notna())
    o['very_short'] = (o.sleep_h <= 5).astype(float).where(o.sleep_h.notna())
    o['age5'] = d['_AGEG5YR'].where(d['_AGEG5YR'] <= 13)
    sexc = next(c for c in ['SEXVAR','SEX1','SEX'] if c in d); o['female'] = (d[sexc] == 2).astype(float).where(d[sexc].isin([1,2]))
    if '_IMPRACE' in d:
        o['race'] = d['_IMPRACE'].map({1:'White',2:'Black',3:'Asian/PI',4:'AIAN/Other',5:'Hispanic',6:'AIAN/Other'})
    else:
        o['race'] = d['_RACE'].map({1:'White',2:'Black',3:'AIAN/Other',4:'Asian/PI',5:'Asian/PI',6:'AIAN/Other',7:'AIAN/Other',8:'Hispanic'})
    o['educ'] = d['_EDUCAG'].map({1:'<HS',2:'HS',3:'Some college',4:'College grad'})
    inc = d['_INCOMG1'].clip(upper=5).where(d['_INCOMG1'] != 9) if '_INCOMG1' in d else d['_INCOMG'].where(d['_INCOMG'] != 9)
    o['income'] = inc.map({1:'<$15k',2:'$15-25k',3:'$25-35k',4:'$35-50k',5:'$50k+'}).fillna('Missing')
    o['employ'] = d['EMPLOY1'].map({1:'Wage employee',2:'Self-employed',3:'Unemployed',4:'Unemployed',5:'Homemaker',6:'Student',7:'Retired',8:'Unable to work'})
    ins = d['HLTHPLN1'] if 'HLTHPLN1' in d else d['_HLTHPLN']; o['uninsured'] = (ins == 2).astype(float).where(ins.isin([1,2]))
    o['renter'] = (d['RENTHOM1'] == 2).astype(float).where(d['RENTHOM1'].isin([1,2,3]))
    o['menthlth14'] = (d['MENTHLTH'].replace({88:0}).where(lambda x: x <= 30) >= 14).astype(float).where(d['MENTHLTH'].isin(list(range(1,31))+[88]))
    o['children'] = (d['CHILDREN'].replace({88:0}).where(lambda x: x < 50) > 0).astype(float)
    o['month'] = d['IMONTH'].astype(str).str.extract(r'(\d+)')[0].astype(float) if d['IMONTH'].dtype == object else d['IMONTH']
    rows.append(o)
ind = pd.concat(rows, ignore_index=True)
ind = ind[ind.state.notna() & ind.short.notna()]
ind.to_parquet('data/processed/brfss_individual.parquet')
print('N individuals', len(ind))

def wmean(g, col): m = g[col].notna(); return np.average(g.loc[m, col], weights=g.loc[m, 'w'])
# --- raw state-year
sy = ind.groupby(['state','year']).apply(lambda g: pd.Series({'short_raw': wmean(g,'short'), 'sleep_mean': wmean(g,'sleep_h'), 'n': len(g)}), include_groups=False).reset_index()

# --- adjusted: weighted LPM with state-year FE via within transformation (FWL)
cc = ind.dropna(subset=['age5','female','race','educ','employ']).copy()
X = pd.get_dummies(cc[['race','educ','income','employ']], drop_first=True, dtype=float)
X = pd.concat([X, pd.get_dummies(cc['age5'].astype(int), prefix='age', drop_first=True, dtype=float), cc[['female']]], axis=1)
cc['sy'] = cc.state + cc.year.astype(str)
w = cc.w.values
codes = pd.factorize(cc.sy)[0]
def demean(a):
    a = np.asarray(a, dtype=float); W = np.bincount(codes, weights=w)
    m = np.stack([np.bincount(codes, weights=w*a[:,j]) for j in range(a.shape[1])], axis=1) / W[:,None]
    return a - m[codes]
Xd = demean(X.values); yd = demean(cc[['short']].values)[:,0]
sw = np.sqrt(w); beta = np.linalg.lstsq(Xd*sw[:,None], yd*sw, rcond=None)[0]
coef = pd.Series(beta, index=X.columns); coef.to_csv('out/brfss_individual_coefs.csv')
cc['resid_adj'] = cc.short - X.values @ beta
natmean = np.average(X.values, axis=0, weights=w) @ beta
adj = cc.groupby(['state','year']).apply(lambda g: np.average(g.resid_adj, weights=g.w), include_groups=False).rename('short_adj').reset_index()
adj['short_adj'] += natmean
sy = sy.merge(adj, on=['state','year'])
# subgroup rates for targeted/placebo tests
def sub(mask, name):
    s = cc[mask].groupby(['state','year']).apply(lambda g: np.average(g.resid_adj, weights=g.w) + natmean, include_groups=False).rename(name).reset_index()
    return s
lowinc = cc.income.isin(['<$15k','$15-25k','$25-35k'])
for m, nme in [((cc.employ=='Wage employee') & lowinc, 'adj_lowinc_wage'), (cc.employ=='Retired', 'adj_retired'), (cc.employ=='Wage employee','adj_wage'), (lowinc,'adj_lowinc'), (~lowinc & (cc.income!='Missing'),'adj_highinc'), (cc.race=='Black','adj_black'), (cc.race=='White','adj_white'), (cc.children==1,'adj_parents')]:
    sy = sy.merge(sub(m, nme), on=['state','year'], how='left')
sy.to_csv('data/processed/brfss_state_year.csv', index=False)
print(coef.round(3).to_string())
print(sy.groupby('year')[['short_raw','short_adj']].mean().round(3))
