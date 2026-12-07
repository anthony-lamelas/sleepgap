"""State x year policy panel for BRFSS sleep years. Effective dates hand-coded from KFF (Medicaid),
A Better Balance / NCSL (paid sick & family leave), NCSL (right-to-work); minimum wage from Vaghul & Zipperer v1.4.0."""
import pandas as pd
ST = ['AL','AK','AZ','AR','CA','CO','CT','DE','DC','FL','GA','HI','ID','IL','IN','IA','KS','KY','LA','ME','MD','MA','MI','MN','MS','MO','MT','NE','NV','NH','NJ','NM','NY','NC','ND','OH','OK','OR','PA','RI','SC','SD','TN','TX','UT','VT','VA','WA','WV','WI','WY']
YEARS = [2013,2014,2016,2018,2020,2022]
medicaid = {s:'2014-01-01' for s in 'AZ AR CA CO CT DE DC HI IL IA KY MD MA MN NV NJ NM NY ND OH OR RI VT WA WV'.split()}
medicaid.update({'MI':'2014-04-01','NH':'2014-08-15','PA':'2015-01-01','IN':'2015-02-01','AK':'2015-09-01','MT':'2016-01-01','LA':'2016-07-01',
                 'VA':'2019-01-01','ME':'2019-01-10','ID':'2020-01-01','UT':'2020-01-01','NE':'2020-10-01','OK':'2021-07-01','MO':'2021-10-01','SD':'2023-07-01','NC':'2023-12-01'})
paid_sick = {'DC':'2008-11-13','CT':'2012-01-01','CA':'2015-07-01','MA':'2015-07-01','OR':'2016-01-01','VT':'2017-01-01','AZ':'2017-07-01','WA':'2018-01-01',
             'MD':'2018-02-11','RI':'2018-07-01','NJ':'2018-10-29','MI':'2019-03-29','NV':'2020-01-01','NY':'2021-01-01','CO':'2021-01-01','ME':'2021-01-01','NM':'2022-07-01','IL':'2024-01-01','MN':'2024-01-01'}
paid_family = {'CA':'2004-07-01','NJ':'2009-07-01','RI':'2014-01-01','NY':'2018-01-01','WA':'2020-01-01','DC':'2020-07-01','MA':'2021-01-01','CT':'2022-01-01','OR':'2023-09-03','CO':'2024-01-01'}
rtw = {s:'1900-01-01' for s in 'AL AZ AR FL GA ID IA KS LA MS NE NV NC ND OK SC SD TN TX UT VA WY'.split()}
rtw.update({'IN':'2012-03-14','MI':'2013-03-28','WI':'2015-03-09','WV':'2016-07-01','KY':'2017-01-09'})
rtw_end = {'MI':'2024-03-31'}
def in_effect(d, s, y, end=None):
    """1 if policy effective by July 1 of survey year (mid-year of BRFSS fieldwork)."""
    if s not in d: return 0
    mid = pd.Timestamp(f'{y}-07-01')
    return int(pd.Timestamp(d[s]) <= mid and (end is None or s not in end or pd.Timestamp(end[s]) > mid))
mw = pd.read_excel('data/raw/minwage/mw_state_annual.xlsx').rename(columns={'State Abbreviation':'state','Year':'year','Annual State Average':'mw_state','Annual Federal Average':'mw_fed'})
mw['mw_eff'] = mw[['mw_state','mw_fed']].max(axis=1)
rows = []
for s in ST:
    for y in YEARS:
        rows.append({'state':s,'year':y,'medicaid_exp':in_effect(medicaid,s,y),'paid_sick':in_effect(paid_sick,s,y),
                     'paid_family':in_effect(paid_family,s,y),'right_to_work':in_effect(rtw,s,y,rtw_end)})
p = pd.DataFrame(rows).merge(mw[['state','year','mw_eff']], on=['state','year'], how='left')
p['mw_above_fed'] = (p.mw_eff - 7.25).clip(lower=0)
p['mw_high'] = (p.mw_eff >= 8.25).astype(int)  # at least $1 above federal
p['labor_index'] = p.paid_sick + p.paid_family + (1 - p.right_to_work) + p.mw_high   # 0-4
p.to_csv('data/processed/policy_panel.csv', index=False)
print(p.groupby('year')[['medicaid_exp','paid_sick','paid_family','right_to_work','mw_high','labor_index']].mean().round(2))
print(p.mw_eff.isna().sum(), 'missing mw')
