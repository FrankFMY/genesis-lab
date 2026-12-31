import hashlib,json
from pathlib import Path
FILES=['agent.py','experiment.py','PLAN.md','analyze.py','freeze.py','draw.json']
def manifest():
    return {f:hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in FILES}
if __name__=='__main__':
    if Path('frozen.json').exists():
        assert json.loads(Path('frozen.json').read_text())==manifest()
    else:
        assert not Path('test.seed').exists()
        with open('frozen.json','x') as out:json.dump(manifest(),out,indent=2)
