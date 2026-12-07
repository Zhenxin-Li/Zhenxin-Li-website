"""Download once; analysis subsequently uses the frozen UCI daily CSV."""
from pathlib import Path
import urllib.request,zipfile,io,json,datetime,hashlib
ROOT=Path(__file__).resolve().parents[1]
raw=ROOT/'data/raw';raw.mkdir(parents=True,exist_ok=True)
url='https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip'
archive=raw/'bike-sharing.zip'
if not archive.exists():
    with urllib.request.urlopen(url,timeout=60) as response:archive.write_bytes(response.read())
    retrieved=datetime.datetime.now(datetime.timezone.utc).isoformat()
else:
    prior=raw/'provenance.json'
    retrieved=json.loads(prior.read_text()).get('retrieved_utc') if prior.exists() else 'existing local archive; retrieval time unknown'
with zipfile.ZipFile(archive) as z:
    for name in ['day.csv','Readme.txt']:(raw/name).write_bytes(z.read(name))
(raw/'provenance.json').write_text(json.dumps({'url':url,'landing_page':'https://archive.ics.uci.edu/dataset/275/bike-sharing-dataset','retrieved_utc':retrieved,'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'day_csv_sha256':hashlib.sha256((raw/'day.csv').read_bytes()).hexdigest(),'license':'CC BY 4.0','credit':'Hadi Fanaee-T and Joao Gama / UCI Machine Learning Repository'},indent=2))
