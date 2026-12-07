"""Download BRFSS annual XPT one year at a time, keep needed columns, delete raw (low disk)."""
import os, sys, zipfile, subprocess, pandas as pd, glob
WANT = ['_STATE','SLEPTIM1','_LLCPWT','_STSTR','_PSU','IYEAR','IMONTH','_AGEG5YR','_AGE80','_AGE_G','SEX','SEX1','SEXVAR','_SEX',
        '_IMPRACE','_RACE','_RACEGR3','_RACE_G1','_HISPANC','EDUCA','_EDUCAG','INCOME2','INCOME3','_INCOMG','_INCOMG1','EMPLOY1',
        'MARITAL','CHILDREN','_CHLDCNT','HLTHPLN1','_HLTHPLN','_HCVU651','_HCVU652','PRIMINSR','MENTHLTH','GENHLTH','_BMI5','_BMI5CAT',
        'VETERAN3','RENTHOM1','_URBSTAT','_METSTAT','MSCODE','ADDEPEV2','ADDEPEV3','_SMOKER3','_RFDRHV5','_RFDRHV7','_RFDRHV8','_RFDRHV9',
        'PREGNANT','EXERANY2','CPDEMO1','CPDEMO1A','CPDEMO1B','NUMADULT','_RFBING5','_RFBING6','DIABETE3','DIABETE4','_MICHD',
        'SLEPDAY1','SLEPSNO2','SLEPDRVN','TYPEWORK','TYPEINDS','HOURSWRK','LSATISFY','SDHSTRES','SDHBILLS','SDHEMPLY','SDHFOOD1','SDHSTRE1']
for y in sys.argv[1:]:
    out = f'data/processed/brfss_{y}.parquet'
    if os.path.exists(out): continue
    z = f'data/raw/brfss{y}.zip'
    subprocess.run(['curl','-sL','-o',z,f'https://www.cdc.gov/brfss/annual_data/{y}/files/LLCP{y}XPT.zip'],check=True)
    zf = zipfile.ZipFile(z); name = zf.namelist()[0]; zf.extract(name,'data/raw'); os.remove(z)
    path = os.path.join('data/raw',name)
    parts = []
    for ch in pd.read_sas(path, format='xport', chunksize=100000):
        ch.columns = [c.strip() for c in ch.columns]
        parts.append(ch[[c for c in WANT if c in ch.columns]])
    df = pd.concat(parts); df['year'] = int(y)
    os.remove(path)
    df.to_parquet(out)
    print(y, df.shape, 'sleep' if 'SLEPTIM1' in df else 'NO SLEEP', sorted(df.columns), flush=True)
