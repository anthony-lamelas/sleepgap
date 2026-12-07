"""Topic-classify every enacted state bill (2011-2023).
1) Map state-assigned LegiScan subject tags (18 tagging states) to ~17 policy topics with rules on the tag text.
2) Train TF-IDF + logistic regression on title+description of those tagged bills.
3) Validate leave-states-out (GroupKFold by state), then predict all enacted bills."""
import re, glob, collections, numpy as np, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.metrics import classification_report, accuracy_score

RESO = r'^(HJ|SJ|HC|SC)|^[A-Z]*[RM]\d'
# first matching rule wins for each tag (order matters)
RULES = [
 ('Ceremonial & designations', r'memorial|commendation|congratulat|recognition|special day|designation|honorary|^resolutions?$|state symbol'),
 ('Government operations', r'state employees|public employees|public officers|retirement system|pension|^retirement'),
 ('Health', r'health insurance|medicaid|medicare'),
 ('Elections & ethics', r'election|voting|voter|ballot|campaign|ethic|lobby|redistrict'),
 ('Civil rights & privacy', r'civil rights|discriminat|privacy|women|minorit|immigra|human rights|lgbt|gender'),
 ('Education', r'educat|school|student|teacher|universit|college|scholarship'),
 ('Health', r'health|medic|hospital|physician|nurs|pharma|prescription|drug|mental|substance abuse|abortion|disease|dental|opioid'),
 ('Labor & employment', r'labor|employment|employer|employee|worker|wage|workforce|job training|unemployment|apprentice|collective bargaining|union'),
 ('Families & social services', r'social service|human service|welfare|famil|child|minor|foster|juvenile|elder|aging|senior|disabilit|poverty|public assistance|food assistance|domestic'),
 ('Housing & property', r'housing|homeless|landlord|tenant|zoning|land use|real property|property interest|real estate|mortgage|eminent domain|community development'),
 ('Transportation', r'transport|highway|road|motor vehicle|vehicle|traffic|aviation|airport|transit|railroad|driver|bridges'),
 ('Environment & energy', r'environment|pollut|water quality|waste|recycl|climate|energy|oil|\bgas\b|electric|utilit|solar|mining|emission'),
 ('Agriculture & natural resources', r'agricultur|farm|livestock|animal|wildlife|fish|hunt|forest|natural resource|water|public land|park|conservation'),
 ('Technology & communications', r'internet|telecom|communication|technolog|\bdata\b|electronic|cyber|broadband|computer'),
 ('Crime, courts & public safety', r'crim|court|judic|judge|law enforcement|police|peace officer|correction|prison|jail|sentenc|penalt|weapon|firearm|evidence|jurisdiction|civil (action|remed)|liabilit|safety|emergency|disaster|fire'),
 ('Taxes & budget', r'tax|appropriat|budget|revenue|\bfunds?\b|bond|\bfees?\b|fiscal|state financ|comptroller|debt'),
 ('Business, finance & licensing', r'commerce|business|corporat|consumer|insurance|bank|financ|licens|occupation|profession|contract|trade|alcohol|gambling|gaming|lotter|advertis|price|cannabis|marijuana'),
 ('Veterans & military', r'veteran|military|national guard'),
 ('Government operations', r'government|state agenc|agencies|legislat|general assembly|governor|secretary of state|attorney general|count(y|ies)|city|cities|municipal|local|special district|board|commission|records|administrative|rule|sunset|public information|state department|officials'),
]
RX = [(t, re.compile(p)) for t, p in RULES]
def tag_topic(tag):
    tag = tag.lower()
    for t, rx in RX:
        if rx.search(tag): return t
    return None
def bill_topic(subjects):
    tags = [x for x in subjects.split('|') if x]
    tops = [t for t in (tag_topic(x) for x in tags) if t]
    if not tops: return None
    c = collections.Counter(tops); best = max(c.values())
    return next(t for t in tops if c[t] == best)   # tie -> earliest tag (states list primary subject first)

s = pd.concat([pd.read_parquet(f) for f in glob.glob('data/raw/legiscan_subjects/*.parquet')])
s = s[(s.subjects != '') & ~s.bill_number.str.match(RESO)].copy()
s['topic'] = s.subjects.map(bill_topic)
s = s.dropna(subset=['topic'])
s['text'] = (s.title.fillna('') + ' . ' + s.description.fillna('')).str.lower()
s = s.drop_duplicates('text')

def model():
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
    stop = list(ENGLISH_STOP_WORDS | {'mcl', 'title', 'chapter', 'section', 'sections', 'subsection', 'code', 'act', 'acts', 'relating',
                                      'revise', 'laws', 'amend', 'amends', 'bill', 'statutes', 'mainecare', 'annotated', 'rsa', 'ilcs', 'nrs'})
    return TfidfVectorizer(ngram_range=(1, 2), min_df=3, max_df=0.5, sublinear_tf=True, stop_words=stop,
                           token_pattern=r'(?u)\b[a-z][a-z]+\b'), \
           LogisticRegression(C=4, max_iter=2000, class_weight='balanced')

log = []
log.append(f'training bills: {len(s)} from {s.state.nunique()} states\n' + s.topic.value_counts().to_string())
pred = pd.Series(index=s.index, dtype=object)
for tr, te in GroupKFold(n_splits=6).split(s, groups=s.state):
    v, m = model(); m.fit(v.fit_transform(s.text.iloc[tr]), s.topic.iloc[tr])
    pred.iloc[te] = m.predict(v.transform(s.text.iloc[te]))
log.append(f'\nLEAVE-STATES-OUT accuracy: {accuracy_score(s.topic, pred):.3f}\n' + classification_report(s.topic, pred, digits=2, zero_division=0))
log.append('accuracy by held-out state:\n' + (s.topic == pred).groupby(s.state).mean().round(2).sort_values().to_string())

v, m = model(); m.fit(v.fit_transform(s.text), s.topic)
b = pd.concat([pd.read_parquet(f, columns=['state', 'session_id', 'year_start', 'special', 'bill_number', 'status_desc', 'title', 'description'])
               for f in glob.glob('data/raw/legiscan_bills/*.parquet')])
b = b[(b.status_desc == 'Passed') & ~b.bill_number.str.match(RESO)].copy()
b['text'] = (b.title.fillna('') + ' . ' + b.description.fillna('')).str.lower()
P = m.predict_proba(v.transform(b.text))
b['topic'] = m.classes_[P.argmax(1)]; b['prob'] = P.max(1)
b.drop(columns=['text']).to_parquet('data/processed/enacted_topics.parquet')
log.append(f'\nENACTED bills classified: {len(b)}; median confidence {b.prob.median():.2f}; share prob<0.4: {(b.prob < 0.4).mean():.2f}\n' + b.topic.value_counts(normalize=True).round(3).to_string())
fn = np.array(v.get_feature_names_out())
log.append('\nTOP TERMS:\n' + '\n'.join(f'{c}: ' + ', '.join(fn[np.argsort(m.coef_[i])[-12:][::-1]]) for i, c in enumerate(m.classes_)))
open('out/topic_validation.txt', 'w').write('\n'.join(log)); print('\n'.join(log))
