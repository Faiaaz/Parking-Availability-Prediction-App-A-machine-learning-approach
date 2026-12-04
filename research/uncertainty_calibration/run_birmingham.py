"""Download the official UCI dataset and run the pilot locally (Python 3.10+)."""
import argparse, subprocess, sys, urllib.request, zipfile, io
from pathlib import Path

HERE=Path(__file__).resolve().parent
URL='https://archive.ics.uci.edu/static/public/482/parking%2Bbirmingham.zip'

def main():
    p=argparse.ArgumentParser();p.add_argument('--csv',type=Path);p.add_argument('--out',type=Path,default=Path('birmingham_results'));p.add_argument('--full',action='store_true');a=p.parse_args()
    csv=a.csv
    if csv is None:
        csv=Path('data/raw/birmingham_uci.csv')
        if not csv.exists():
            with urllib.request.urlopen(URL,timeout=90) as response: raw=response.read()
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                names=[n for n in z.namelist() if Path(n).name=='dataset.csv']
                if len(names)!=1: raise ValueError('Expected exactly one dataset.csv in official archive')
                content=z.read(names[0]);csv.parent.mkdir(parents=True,exist_ok=True);csv.write_bytes(content)
        print('Official dataset path:',csv,flush=True)
    if not csv.is_file(): raise FileNotFoundError(csv)
    if a.out.exists() and any(a.out.iterdir()): raise FileExistsError('Choose a new output directory to prevent mixing runs')
    cmd=[sys.executable,str(HERE/'experiment.py'),'--csv',str(csv),'--out',str(a.out),'--horizons']+(['30','60','120'] if a.full else ['60'])+['--folds','3','--seeds']+(['42','43','44'] if a.full else ['42'])+['--save-predictions']
    subprocess.run(cmd,check=True)
    subprocess.run([sys.executable,str(HERE/'analyze_sites.py'),'--metrics',str(a.out/'site_metrics.csv'),'--out',str(a.out/'site_analysis')],check=True)

if __name__=='__main__': main()
