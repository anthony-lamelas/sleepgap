import pandas as pd, numpy as np, statsmodels.formula.api as smf, warnings; warnings.filterwarnings('ignore')
sy = pd.read_csv('data/processed/brfss_state_year.csv'); p = pd.read_csv('data/processed/policy_panel.csv')
d = sy.merge(p, on=['state','year'])
for c in [c for c in d if c.startswith('adj_') or c.startswith('short_')]: d[c] = d[c]*100
DIV = {'CT':1,'ME':1,'MA':1,'NH':1,'RI':1,'VT':1,'NJ':2,'NY':2,'PA':2,'IL':3,'IN':3,'MI':3,'OH':3,'WI':3,'IA':4,'KS':4,'MN':4,'MO':4,'NE':4,'ND':4,'SD':4,
       'DE':5,'DC':5,'FL':5,'GA':5,'MD':5,'NC':5,'SC':5,'VA':5,'WV':5,'AL':6,'KY':6,'MS':6,'TN':6,'AR':7,'LA':7,'OK':7,'TX':7,'AZ':8,'CO':8,'ID':8,'MT':8,'NV':8,'NM':8,'UT':8,'WY':8,'AK':9,'CA':9,'HI':9,'OR':9,'WA':9}
d['div'] = d.state.map(DIV); d['t'] = d.year - 2013
def est(o, pl, rhs, data=d):
    dd = data.dropna(subset=[o]); m = smf.wls(f'{o} ~ {pl} + {rhs}', data=dd, weights=dd.n).fit(cov_type='cluster', cov_kwds={'groups': dd.state})
    return f"{m.params[pl]:+.2f} [{m.pvalues[pl]:.2f}]"
specs = {'base: state+year FE':'C(state)+C(year)', 'division x year FE':'C(state)+C(div):C(year)',
         'state linear trends':'C(state)+C(year)+C(state):t'}
for pl in ['paid_sick','paid_family','mw_above_fed','labor_index','medicaid_exp']:
    print(f'\n##### {pl}')
    r = {}
    for nm, rhs in specs.items():
        r[nm] = {o: est(o, pl, rhs) for o in ['short_adj','adj_wage','adj_lowinc_wage','adj_retired']}
    r['drop 2020'] = {o: est(o, pl, specs['base: state+year FE'], d[d.year!=2020]) for o in ['short_adj','adj_wage','adj_lowinc_wage','adj_retired']}
    print(pd.DataFrame(r).T.to_string())
# Formal targeted-vs-placebo difference: stack wage-employee and retiree cells
st = pd.concat([d.assign(y=d.adj_wage, grp=1), d.assign(y=d.adj_retired, grp=0)]).dropna(subset=['y'])
print('\n##### Stacked test: (wage employees - retirees) differential effect')
for pl in ['paid_sick','paid_family','mw_above_fed','labor_index','medicaid_exp']:
    for nm, rhs in [('state+year FE','C(state):C(grp)+C(year):C(grp)'), ('div x year FE','C(state):C(grp)+C(div):C(year):C(grp)')]:
        m = smf.wls(f'y ~ {pl}:grp + {pl} + {rhs}', data=st, weights=st.n).fit(cov_type='cluster', cov_kwds={'groups': st.state})
        k = f'{pl}:grp'; print(f'{pl:14s} {nm:14s} diff {m.params[k]:+.2f} [p={m.pvalues[k]:.3f}]')
