"""Find state bills explicitly about sleep (all statuses), 2011-2023+ sessions."""
import pandas as pd, glob, re
b = pd.concat([pd.read_parquet(f) for f in glob.glob('data/raw/legiscan_bills/*.parquet')], ignore_index=True)
b['prefix'] = b.bill_number.str.extract(r'^([A-Z]+)')[0]
b['resolution'] = b.prefix.str.contains(r'R|M', na=False) | b.prefix.isin(['HJ','SJ','HC','SC'])
b['text'] = (b.title.fillna('') + ' || ' + b.description.fillna('')).str.lower()
b['year'] = b.year_start.astype(int)
CAT = {
 'Daylight saving / clock time': r"daylight sav|(permanent|year-round|year round) (standard )?time|observe standard time|standard time (year|all)|exempt\w* .{0,40}daylight",
 'School start times':           r"school start time|start time\w* .{0,40}(high|middle|secondary) school|(high|middle|secondary) school\w* .{0,40}start time|bell time|instructional day .{0,30}(begin|start)\w* .{0,20}(8|8:30|later)",
 'Work hours & fatigue':          r"mandatory overtime|nurse staffing|(nurse|hospital|patient)\w* staffing ratio|staffing ratio\w* .{0,30}(nurse|hospital|patient)|hours[- ]of[- ]service|consecutive hours|drowsy driv|driver fatigue|fatigue management|resident physician\w* .{0,30}hours|maximum (number of )?hours .{0,30}(work|shift)",
 'Infant safe sleep':             r"safe sleep|sudden (unexpected )?infant death|\bsids\b|infant sleep|crib bumper|inclined sleep",
 'Sleep health & disorders':      r"sleep apnea|sleep disorder|sleep medicine|polysomnograph|sleep technolog|insomnia|narcolepsy|sleep study|sleep deprivation|sleep health",
 'Sleeping in public / camping':  r"unauthorized camping|(public|urban) camping|camping .{0,40}(public property|homeless|unhoused)|sleep\w* (in|on) (public|a public|vehicle|car)|homeless\w* .{0,60}camp|(homeless|unhoused|unsheltered)\w* .{0,60}encampment|encampment\w* .{0,60}(homeless|unhoused|public|right-of-way|highway|sensitive)",
}
for k, rx in CAT.items(): b[k] = b.text.str.contains(rx, regex=True)
b['any_sleep'] = b[list(CAT)].any(axis=1)
s = b[b.any_sleep & ~b.resolution].copy()
s['category'] = s[list(CAT)].idxmax(axis=1)
s['enacted'] = s.status_desc.eq('Passed')
s[['state','year','session_name','bill_number','status_desc','enacted','category','title','description']].to_csv('data/processed/sleep_bills.csv', index=False)
print('total bills (non-resolution):', (~b.resolution).sum(), ' sleep-related:', len(s), ' enacted:', s.enacted.sum())
print(s.groupby('category').agg(introduced=('enacted','size'), enacted=('enacted','sum'), states=('state','nunique')))
print(s.pivot_table(index='year', columns='category', values='enacted', aggfunc='size', fill_value=0))
