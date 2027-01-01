"""Verify the current edition of Genesis 01-14 or unpack it in the original layout."""
import argparse,hashlib,json,zipfile
from pathlib import Path
base=Path(__file__).resolve().parents[1]
def check(ok,p):
    if not ok:raise ValueError(str(p))
def safe(root,p):
    q=(root/p).resolve()
    check(q.is_relative_to(root.resolve()) and not Path(p).is_absolute(),p)
    return q
def verify(d,revisions,dest=None):
    n=d['edition']
    src=base/'studies'/f'{n:02}'
    packed=set(d['packed']); paths=d['files']
    check(packed<=paths.keys(),src)
    # Data and experimental programs always use the original release digests.
    edits=revisions.get(f'{n:02}',{})
    editorial={'README.md','PLAN.md','TECHNICAL.md','WORD_PLAN.md','ORIGIN_PLAN.md',
               'paper.py','lab.in','REVIEW.md','data/README.md','results.sha256','SHA256SUMS',f'Genesis-{n}-Lab.html',
               'Genesis-Report.md',f'Genesis-{n}-Report.md',f'Genesis-{n}-Report.pdf',
               f'Genesis-{n}-Final.pdf'}
    check(edits.keys() <= (editorial & paths.keys()) - packed,
          f'{n:02} has an invalid editorial revision')
    # A study's pre-run commitment takes precedence over editorial revisions.
    # Check before writing any file, even when only verifying the checkout.
    if n in (3, 4):
        frozen=json.loads((src/'frozen.json').read_text())
        for name,digest in frozen.items():
            check(name in paths and paths[name]==digest and edits.get(name,digest)==digest,
                  f'{n:02}/{name} conflicts with frozen.json')
    if dest:
        out=dest/f'{n:02}'
        if out.exists():raise FileExistsError(f'Use a fresh destination. {out} already exists.')
    with zipfile.ZipFile(src/'records.zip')as z:
        check(sorted(z.namelist())==sorted(packed),src)
        for p,h in paths.items():
            body=z.read(p)if p in packed else safe(src,p).read_bytes()
            check(hashlib.sha256(body).hexdigest()==edits.get(p,h),f'{n:02}/{p} failed verification')
            if dest:
                dst=safe(out,p);dst.parent.mkdir(exist_ok=True,parents=True)
                with dst.open('xb')as f:f.write(body)
    print(f'{n:02} | {len(paths)} files verified ({len(edits)} editorial revisions)')
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--edition',type=int,choices=range(1,15))
    parser.add_argument('--out',type=Path,help='write unpacked editions to a fresh directory')
    a=parser.parse_args()
    studies=json.loads((base/'docs/provenance.json').read_text())
    revisions=json.loads((base/'docs/revisions.json').read_text())['files']
    check(revisions.keys() <= {f"{d['edition']:02}" for d in studies},'Unknown revised study')
    for d in studies:
        if a.edition is None or d['edition']==a.edition:verify(d,revisions,a.out)
if __name__=='__main__':main()
