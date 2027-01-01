# Genesis 18.0 · When does a controller test its own influence?

[English technical note · PDF](../../papers/Genesis-18.pdf) · [Report · RU](Genesis-18-Report.pdf) · [Offline lab · RU](Genesis-18-Lab.html) · [Proofs and audit](REVIEW.md) · [Protocol](PLAN.md) · [Follow-up design](FOLLOWUP.md) · [Data](results/)

A controller can probe a wire or stop and route its next motor command. The wire either responds to the controller or echoes an outside cue. An initially blank controller draws random instructions and permanently keeps the first consecutive repeat at each memory state. Nothing tells it when to check, when to stop or whether it chose correctly.

**Nine of 200 million starts** fixed every needed instruction in a restricted binary task. All nine policies initiate an experiment, stop on a conclusive reply, switch the command on an ambiguous one and route a fresh signal correctly. A separate calculation predicted 8.606. Chance fixation of local habits accounts for the frequency. This demonstrates a route to the behaviour. It leaves the origin of a motive open.

## Inspect one life

Open the downloaded HTML with JavaScript enabled. The first example is **176852414**, the shortest of the nine logged successes. It fixed the last required instruction in episode 22. In panel 01 change the wire to a passive one or override the first command. In panel 02 start with empty cells and move forward to each fixation. Panel 03 shows what happens if a working wire can invert its signal. Panel 04 distinguishes an intention from the physical wire carrying it. Panel 05 compares minimum memory sizes. All data are embedded.

## Distinct claims and denominators

| Test | Result | Interpretation |
|---|---|---|
| Original one-colour task with unknown polarity on both types | 512 of 41,278,242,816 fixed circuits pass every legal prefix | A clock can match all ordinary free runs |
| Live wire always transmits faithfully | 768 of the same number pass all prefixes | The correct stopping decision now depends on the reply |
| Blank habits, relative memory, three exploratory cohorts | 3,170 of three million master their own trajectories, zero cover all histories | Consolidation of the first command can prevent exposure to the opposite start |
| Conditional follow-up estimate | 4,517 completions per million, **given a compatible latent table** | Multiply by 1/104,976 before predicting the direct rate |
| Fixed direct sample, faithful wire and relative memory | 9 of 200 million starts cover every required history | Estimated incidence 4.5 per 100 million, 95% binomial interval 2.06–8.54 |

The early-stop policy controls the next command in 100% of noiseless faithful episodes using 1.75 probes on average. A schedule whose length is fixed before the replies can reach at most 93.75% at that same mean. If the working wire is inverted with a fixed episode probability α, the advantage of that unchanged policy is (1−6α)/16. This comparison is conditional on the policy being present. It is not the accuracy of the entire population.

## Small checks and full data

Use a writable copy here. The standalone certificate reads no data or other project modules. It checks the raw encoders, constructs a 14-episode positive-probability witness, checks the equal-budget inequality and distinguishes memory states in small cases. The quick command additionally checks the archived traces and tables.

```sh
python certificate.py
python run.py --quick
sha256sum -c SHA256SUMS
```

For the full data run use CPython 3.12 and a GNU-compatible C++17 compiler. We used CPython 3.12.16 and g++ 14.2.0 on Linux. Set `CXX` to the compiler executable if needed. No network access or Python packages outside the standard library are required. The command overwrites 28 CSV files and reruns the checks. The two large programs process the same sample in separate implementations. Default concurrency is one. To reproduce the clean rebuild use the following commands.

```sh
python run.py --data --jobs 3
sha256sum -c SHA256SUMS
```

To rebuild the presentations, Node.js is needed only for testing the lab. For the report install [the pinned packages](requirements-report.txt) and set `PLEX_DIR` to the local directory containing `IBMPlexSans_400Regular.ttf` and `IBMPlexSans_700Bold.ttf`. The standalone fonts are not included. Other font files may change PDF bytes.

```sh
python build_lab.py
node check_lab.cjs
python paper.py
```

The Node test uses a minimal DOM. It verifies all logged steps, 108 scenarios, 301 inversion settings, the bypass and memory calculations. Browser layout is outside this test.

## Data dictionary

In all directories relative to this README, CSVs are under [results/](results/). H=1 denotes a live wire. A polarity bit b=1 inverts its output. X is the independently shown cue. A relative action follows or opposes X. The physical response is stored relative to X in the named memory. The two ternary digits of an address are blank, observed 0, or observed 1. Their place values are 1 and 3. A one-colour **faithful** live link never reaches address 5. Codes 0–1 follow, 2–3 oppose, 4–5 stop on paths 0 and 1. The low bit matters for fixation even on a probing instruction.

| Source | CSV names | Contents |
|---|---|---|
| [cells.py](cells.py), [enumerate.cpp](enumerate.cpp) | `encoders`, `partition`, `census`, `enumeration`, `circuits` | Fixed tables, symbolic multiplicities and all successful circuit IDs. Motor IDs are base three. Route IDs are binary with state zero least significant |
| [paths.cpp](paths.cpp) | `population`, `simulation` | Exact and sampled cumulative outcomes up to 32 probes. Counts at t include a stop directly after t commands. `identified` tracks whether a diagnostic pair occurred, regardless of memory |
| [comparison.py](comparison.py) | `timing`, `transfer`, `twins`, `noise` | Earlier feedback rule, two imposed trials, matched bypass and two explicit repetition baselines |
| [memory.py](memory.py), [worlds.py](worlds.py) | `memory`, `minimal_tables`, `worlds` | Reachable possibilities, state counts, uniform table priors and composed witnesses. Very small proportions are in base-ten logs |
| [extensions.py](extensions.py) | `faithful`, `orders`, `monitor` | Other polarity assumption, shared rank permutations and global override |
| [budget.py](budget.py) | `budget`, `policies`, `noisy_stop` | Exact adaptive versus scheduled performance, three full slices of the 202-policy sweep and separate response noise |
| [development.cpp](development.cpp) | `development`, `examples` | Unselected cohorts. The last three columns of development are projected stop probabilities on the two forced singleton types as integer numerators and a common denominator. An unfrozen state has next-stop probability 1/3 |
| [conditioned.cpp](conditioned.cpp) | `conditional` | Paired sampling given a compatible latent table. The forced-first column group is an external control |
| [direct.cpp](direct.cpp), [shadow.cpp](shadow.cpp) | `direct`, `lives`, `shadow` | Follow-up counts, every successful history to fixation and an alternative traversal. Life IDs start at zero. Frozen, missing and reachable are bit masks in the shadow file |
| [audit_lives.py](audit_lives.py), [statistics18.py](statistics18.py) | `replay`, `interval` | Event replay, laboratory codes, conditional forecast and binomial interval |

The first five [seeds](seeds.txt) initialize the original simulation conditions in file order. The next three initialize 8, 3 and 16 ticks. The ninth is for conditional sampling. These use `mt19937_64`. The low 32 bits of seed ten initialize `mt19937` in both large programs. Identical starts in the audit are counted once. For the direct study the case horizon is 512 episodes of up to eight ticks. Reaching a verdict permits early termination. A replay can therefore end inside an episode.

The [prospective log](https://github.com/FrankFMY/genesis-lab/blob/bcc6679a8da4b58c409e66241a0428d205e4d886/studies/18/PLAN.md) and [sampling commitment](https://github.com/FrankFMY/genesis-lab/blob/4c8c38b9d96a3bed72addd47d72d7b556108db3e/studies/18/FOLLOWUP.md) mark separate stages. The proofs, simulations and reproduction checks are internal. Artem Prianishnikov asked the research question. ChatGPT designed and implemented the models, ran the experiments and prepared these materials. No scientific priority or independent review is claimed.
