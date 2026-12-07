"""Hand curation of enacted sleep bills (reviewed Dec 6 2026 from titles/descriptions)."""
import pandas as pd
e = pd.read_csv('out/enacted_sleep_bills.csv')
FALSE_POS = {('MS','SB2773'),('MT','SB1'),('NY','J00185'),('NY','J02372'),('NY','J00972'),('MD','HB216'),('CT','SB01070'),('MN','HF2214'),
             ('OR','SB712'),('OR','SB719'),('OR','SB1546'),('IL','HB4666'),('IL','SB2360'),('TX','HB1631'),('MD','HB26'),('DE','HB81')}
UNCERTAIN = {('OH','HB394'),('OH','SB276')}
COMPANION_DUPES = {('TN','HB0247'),('TN','SB1528'),('TN','HB1539'),('MD','SB641'),('MD','SB350'),('MD','SB951'),('NY','A08419'),('NY','S03788'),
                   ('TN','HB0978'),('TN','HB1800'),('TN','SB1719'),('TN','SB1074'),('TN','HB0334'),('NY','S07408')}
WORK_DIR = {  # direction of work-hour laws
 'protects': {('WA','HB1290'),('MN','HF588'),('OR','SB469'),('CT','SB00855'),('IL','SB0626'),('NY','S06578'),('WA','HB1155'),('OR','HB2230'),
              ('OR','HB3016'),('CO','HB1401'),('OR','SB1513'),('WA','HB2061'),('OR','HB2697'),('NY','A00970'),('IL','HB3890'),('IL','SB1750')},
 'loosens':  {('AL','HB298'),('KY','HB133'),('FL','H0725'),('WI','SB669'),('MI','HB4732')},
 'safety/awareness': {('UT','SB0149S01'),('AL','SB20'),('IL','SB1582')},
 'neutral/regulatory': {('DC','B22-0424'),('DC','B23-0752'),('LA','HB958')}}
key = list(zip(e.state, e.bill_number))
e['status_review'] = ['false positive' if k in FALSE_POS else 'uncertain' if k in UNCERTAIN else 'companion duplicate' if k in COMPANION_DUPES else 'confirmed' for k in key]
e['work_direction'] = [next((d for d, s in WORK_DIR.items() if k in s), '') for k in key]
e.to_csv('out/enacted_sleep_bills_curated.csv', index=False)
c = e[e.status_review=='confirmed']
print('confirmed unique laws:', len(c), 'of', len(e), '| false positives', (e.status_review=='false positive').sum(), '| dupes', (e.status_review=='companion duplicate').sum())
v = pd.read_csv('data/processed/pres_vote.csv'); r = v[v.eyear==2020].set_index('state').rep2
c = c.assign(lean=pd.cut(c.state.map(r), [0,45,55,100], labels=['Blue','Purple','Red']))
print(c.pivot_table(index='category', columns='lean', values='bill_number', aggfunc='size', fill_value=0, observed=False))
w = c[c.category=='Work hours & fatigue']
print('\nWork-hour laws by direction x lean:'); print(w.pivot_table(index='work_direction', columns='lean', values='bill_number', aggfunc='size', fill_value=0, observed=False))
print('\nDST laws: contingent on Congress?', c[c.category.str.startswith('Day')][['state','year','title']].to_string(index=False))
