import json, random
from pathlib import Path
rng=random.Random(int(Path('drawseed').read_text()))
print(json.dumps(dict(H=rng.choice([217,240,256,300,384,512]),K=rng.choice([6,12,18,24,30]),fixed=rng.randrange(8),noise=rng.choice([.025,.05,.075,.1,.125]),audit_seed=rng.getrandbits(63)),indent=2))
