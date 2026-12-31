from smt import test
from pathlib import Path
from multiprocessing import Pool
if __name__=='__main__':
    words=sorted(set(Path('remaining.txt').read_text().split()))
    with Pool(6) as pool:r=pool.map(test,words)
    print([x for x in r if ',sat,' not in x][:10])
    assert all(',sat,' in x for x in r)
    Path('certificates.csv').write_text('word,kind,start,end,law\n'+'\n'.join(r)+'\n')
