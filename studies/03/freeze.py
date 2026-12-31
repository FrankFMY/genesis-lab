from pathlib import Path
import hashlib,json
files=['PLAN.md','agent.py','worlds.py','study.py','analyze.py','freeze.py']
def manifest():
    return {f:hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in files}
if __name__=='__main__':
    if Path('frozen.json').exists():
        assert json.loads(Path('frozen.json').read_text())==manifest()
        print('Protocol matches frozen copy')
    else:
        assert not Path('test.seed').exists()
        with open('frozen.json','x') as out:json.dump(manifest(),out,indent=2)
