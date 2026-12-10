"""Fetch one recent regular session per state in LegiScan JSON format to get state-assigned subject tags.
Keeps only bill_number/title/description/status/subjects; the zip is never written to disk."""
import json, os, base64, zipfile, io, requests, pandas as pd
os.makedirs('data/raw/legiscan_subjects', exist_ok=True)
key = os.environ['LEGISCAN_API_KEY']
dl = json.load(open('data/raw/legiscan_datasetlist.json'))
reg = [d for d in dl if not d.get('special') and d['state_id'] <= 51 and d['year_start'] in (2019, 2021)]
pick = {}
for d in sorted(reg, key=lambda d: d['year_start']):   # prefer 2019, fall back to 2021
    pick.setdefault(d['state_id'], d)
for sid, d in sorted(pick.items()):
    out = f"data/raw/legiscan_subjects/{d['session_id']}.parquet"
    if os.path.exists(out):
        continue
    try:
        r = requests.get('https://api.legiscan.com/', params={'key': key, 'op': 'getDataset', 'id': d['session_id'],
                         'access_key': d['access_key'], 'format': 'json'}, timeout=600).json()
        z = zipfile.ZipFile(io.BytesIO(base64.b64decode(r['dataset']['zip'])))
        recs = []
        for n in z.namelist():
            if '/bill/' not in n:
                continue
            b = json.loads(z.read(n))['bill']
            recs.append(dict(state=b['state'], session_id=d['session_id'], year=d['year_start'], bill_number=b['bill_number'],
                             title=b.get('title', ''), description=b.get('description', ''), status=b.get('status'),
                             subjects='|'.join(s['subject_name'] for s in b.get('subjects', []))))
        df = pd.DataFrame(recs); df.to_parquet(out)
        print(d['state_id'], df.state.iat[0] if len(df) else '?', len(df), 'tagged', round((df.subjects != '').mean(), 2) if len(df) else 0, flush=True)
    except Exception as e:
        print('ERR', sid, d['session_id'], type(e).__name__, flush=True)  # not str(e): it can contain the API key URL
