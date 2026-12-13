"""Cache three public FRED series with source URLs and capture hashes."""
from pathlib import Path
import urllib.request,json,hashlib,datetime,time
R=Path(__file__).resolve().parents[1]
folder=R/'data/raw';folder.mkdir(parents=True,exist_ok=True)
manifest=[]
for series in ['GDPC1','GDPDEF','FEDFUNDS']:
    url=f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}&cosd=1984-01-01&coed=2007-12-31'
    file=folder/f'{series}.csv'
    previous=folder/f'{series}_source.json'
    if not file.exists():
        with urllib.request.urlopen(url,timeout=60) as response:file.write_bytes(response.read())
        retrieved=datetime.datetime.now(datetime.timezone.utc).isoformat()
        time.sleep(.5)
    else:retrieved=json.loads(previous.read_text())['retrieved_utc'] if previous.exists() else 'unknown'
    info={'series':series,'url':url,'source_page':f'https://fred.stlouisfed.org/series/{series}','retrieved_utc':retrieved,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()}
    previous.write_text(json.dumps(info,indent=2));manifest.append(info)
    print(series,file.stat().st_size,flush=True)
(folder/'manifest.json').write_text(json.dumps(manifest,indent=2))
