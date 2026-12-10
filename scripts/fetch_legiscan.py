"""Download LegiScan CSV datasets (bills.csv only) for state sessions 2011-2023."""
import os, json, base64, zipfile, io, time, requests, pandas as pd
k = os.environ['LEGISCAN_API_KEY']
dl = json.load(open('data/raw/legiscan_datasetlist.json'))
sel = [d for d in dl if 2011 <= d['year_start'] <= 2023 and d['state_id'] <= 51]
outdir = 'data/raw/legiscan_bills'; os.makedirs(outdir, exist_ok=True)
for i, d in enumerate(sel):
    fn = f"{outdir}/{d['session_id']}.parquet"
    if os.path.exists(fn): continue
    for attempt in range(3):
        try:
            r = requests.get('https://api.legiscan.com/', params={'key': k, 'op': 'getDataset', 'id': d['session_id'], 'access_key': d['access_key'], 'format': 'csv'}, timeout=180).json()
            z = zipfile.ZipFile(io.BytesIO(base64.b64decode(r['dataset']['zip'])))
            name = [n for n in z.namelist() if n.endswith('/bills.csv')][0]
            b = pd.read_csv(z.open(name), dtype=str)
            b['state'] = name.split('/')[0]
            for c in ['year_start', 'year_end', 'special', 'session_name']: b[c] = d[c]
            b[['state','session_id','year_start','year_end','special','session_name','bill_number','status','status_desc','status_date','title','description','committee','last_action','last_action_date']].to_parquet(fn)
            break
        except Exception as e:
            print('ERR', d['session_id'], type(e).__name__, flush=True); time.sleep(5)
    if i % 25 == 0: print(i, len(sel), d['state_id'], d['year_start'], flush=True)
    time.sleep(0.3)
print('DONE')
