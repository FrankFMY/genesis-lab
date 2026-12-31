import random,json
from pathlib import Path
seed=int(Path("seed").read_text())
r=random.Random(seed)
d=dict(seed=seed,extra_test=r.choice(['stuck_sensor','faulty_memory','noisy_sensor','skipped_steps','intermittent_blackout','inverted_wiring']),change=r.choice([31,37,43,47,53,59]),mystery_p=r.choice([1,2,3,7,9,16,19,22,25,40]))
print(json.dumps(d,indent=2))
