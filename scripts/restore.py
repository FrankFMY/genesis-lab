"""Verify Genesis 01-14 in place, or recover the original directory layout."""
import argparse,hashlib,json,sys,zipfile
from pathlib import Path
base=Path(__file__).resolve().parents[1]
def check(ok,p):
    if not ok:raise ValueError(str(p))
def safe(root,p):
    q=(root/p).resolve()
    check(q.is_relative_to(root.resolve()) and not Path(p).is_absolute(),p)
    return q
def verify(d,dest=None):
    n=d['edition']
    src=base/'studies'/f'{n:02}'
    packed=set(d['packed']); paths=d['files']
    check(packed<=paths.keys(),src)
    if dest:
        out=dest/f'{n:02}'
        if out.exists():raise FileExistsError(f'Use a fresh destination. {out} already exists.')
    with zipfile.ZipFile(src/'records.zip')as z:
        check(sorted(z.namelist())==sorted(packed),src)
        for p,h in paths.items():
            body=z.read(p)if p in packed else safe(src,p).read_bytes()
            check(hashlib.sha256(body).hexdigest()==h,f'{n:02}/{p} differs from the original release')
            if dest:
                dst=safe(out,p);dst.parent.mkdir(exist_ok=True,parents=True)
                with dst.open('xb')as f:f.write(body)
    print(f'{n:02} | {len(paths)} original files verified')
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--edition',type=int,choices=range(1,15))
    parser.add_argument('--out',type=Path,help='write unpacked editions to a fresh directory')
    a=parser.parse_args()
    for d in json.loads((base/'docs/provenance.json').read_text()):
        if a.edition is None or d['edition']==a.edition:verify(d,a.out)
if __name__=='__main__':main()
