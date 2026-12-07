"""Rule-based classification of enacted state bills into policy buckets (title + description)."""
import pandas as pd, glob, re
def load():
    b = pd.concat([pd.read_parquet(f) for f in glob.glob('data/raw/legiscan_bills/*.parquet')], ignore_index=True)
    b['prefix'] = b.bill_number.str.extract(r'^([A-Z]+)')[0]
    is_res = b.prefix.str.contains(r'R|M', na=False) | b.prefix.isin(['HJ','SJ','HC','SC'])
    b = b[~is_res & (b.status_desc == 'Passed')].copy()
    b['text'] = (b.title.fillna('') + ' || ' + b.description.fillna('')).str.lower()
    b['year'] = pd.to_datetime(b.status_date, errors='coerce').dt.year.fillna(b.year_start.astype(int)).astype(int)
    return b
B = {
 'labor':      r"minimum wage|\bwages?\b|overtime|sick leave|paid leave|family (and medical )?leave|collective bargaining|labor union|\bunions?\b|right[- ]to[- ]work|workers'? compensation|unemployment (compensation|insurance|benefits)|employment security|work schedul|scheduling|hours of (work|labor)|employee protections?|wage theft|paycheck|employer",
 'safety_net': r"public assistance|temporary assistance|\btanf\b|supplemental nutrition|\bsnap\b|food stamp|earned income (tax )?credit|child tax credit|low[- ]income|poverty|welfare|food (insecurity|bank)|energy assistance|liheap|cash assistance",
 'health':     r"medicaid|health insurance|health (benefit|coverage|plan)|uninsured|behavioral health|mental health|substance use|addiction|telehealth|telemedicine|primary care|community health",
 'family':     r"child ?care|day ?care|parental leave|maternity|paternity|pregnan|postpartum|maternal|infant|newborn|early childhood|pre-?k|prekindergarten",
 'housing':    r"housing|landlord|tenant|eviction|\brent(al|ers?)?\b|homeless|affordable housing|shelter",
 'justice':    r"sentenc|incarcerat|correctional|prison|\bjail|law enforcement|police|felony|misdemeanor|criminal (offense|penalt)|parole|probation",
 'environment':r"climate|emissions?|greenhouse|air quality|air pollution|extreme heat|\bheat\b|renewable energy|clean energy|pollut|environmental justice",
 'sleep':      r"\bsleep|school start|start times?\b.*school|school.*start times?|daylight sav|standard time|\bfatigue|drowsy|hours[- ]of[- ]service|mandatory overtime|nurse staffing|shift work|apnea|noise|camping|sleeping in public|quiet hours",
}
DIR = {  # direction cues for labor/safety net
 'labor_expand':  r"increas\w* (the )?minimum wage|minimum wage increase|paid sick|paid (family|medical) leave|earned sick|predictive schedul|fair workweek|prohibit\w* mandatory overtime|wage theft|collective bargaining rights|equal pay|heat (illness|stress) prevention",
 'labor_restrict':r"right[- ]to[- ]work|preempt|prohibit\w* (a )?(political subdivision|local government|municipalit|count(y|ies)|cit(y|ies))\w* .{0,60}(wage|leave|benefit|schedul)|uniform(ity)? .{0,40}(wage|leave|employ)|work requirements?|repeal\w* .{0,30}prevailing wage|prevailing wage .{0,20}repeal|paycheck (protection|deduction)",
}
def classify(b):
    for k, rx in {**B, **DIR}.items(): b[k] = b.text.str.contains(rx, regex=True)
    return b
if __name__ == '__main__':
    b = classify(load()); b.to_parquet('data/processed/bills_enacted_classified.parquet')
    print(len(b), 'enacted bills;', b.state.nunique(), 'states')
    print(b[list(B)+list(DIR)].mean().round(3))
