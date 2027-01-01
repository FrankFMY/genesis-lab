# Genesis 16.0 · First passage and the size of a future action set

[English technical note · PDF](../../papers/Genesis-16.pdf) · [Report · RU](Genesis-16-Report.pdf) · [Offline lab · RU](Genesis-16-Lab.html) · [Technical note and proofs](REVIEW.md) · [Plan recorded before the screen](PLAN.md) · [Checksums](SHA256SUMS)

**Can a system with no reward signal consistently reach the room that will offer more control?**



Start with 54 buttons behind each door. In A, three groups of 12 and nine groups of 2 lead to 12 distinct lamps. In B, one group of 18 and nine groups of 4 lead to 10 lamps. All group sizes and both counts are even. Uniform actions give matching entropy and collision probability. Yet a memoryless walk through the wires reaches A with probability **1805/3482 ≈ 51.84%**. Give each button its own exit wire and that advantage vanishes. The calculation measures a physical bias. It does not show that the particle values anything.

## What survives testing?

| Mechanism | Positive result | Limitation |
|---|---|---|
| First exit of one particle | A common exit weight of at most $4/q$ and greater than zero orders every unequal pair in the deterministic model. The uniform constant 4 is sharp. | At weight 1 the first tie occurs at 10 buttons and the first inversion at 11. Equal menus can receive different responses. |
| Two copies, different button schedules | 64 of 4,096 deterministic combinations obey the same increasing curve and a shared replay control. A finite certificate and a proof cover any number of buttons. | 64 also favour the smaller menu. None passes the strong test with independent starts and binary gates. Separate recordings can spoof the effect. |
| Noisy three-output buttons | Random packing favours the larger zero-error menu in 130 of 143 unequal comparisons. | 13 inversions, including 3 at matched parity. Of 69 equal-menu pairs, 68 also show unequal choices. |

The old cycle-length explanation from [Genesis 15](https://github.com/FrankFMY/genesis-lab/tree/main/studies/15) is unnecessary here. The primary channel has changed. Under the original regular noisy wiring both the simple walk and the OR device tie. See [the precise limits](REVIEW.md). No conclusion about spontaneous motivation, subjective value or consciousness follows.

## Reproduce

Run from this directory. The tested environment used CPython 3.12.16 and GCC 14.2. The data and certificates require no Python packages. Use normal Python with assertions enabled.

```sh
python certificate.py
python run.py --quick
python run.py --data
node check_lab.cjs
sha256sum -c SHA256SUMS
```

* The first command is independent of every CSV and of the main enumeration. It verifies the finite step for arbitrary real gate probabilities. Read the general argument in [Theorem 2](REVIEW.md#theorem-2--classification-of-the-strong-test).
* `--quick` runs that certificate plus a separate audit of the published CSVs. It checks labelled small systems, exact boundary equations, the per-button exit control, the two-button intervention, explicit 15-button packings and seeded trajectories.
* `--data` or no argument rebuilds all 20 CSVs in a writable copy. Set `CXX` to your C++17 compiler if it is not `g++`. The compiled executable is temporary. For exact byte comparisons use the tested Python version. The small random draws and simulations depend on its random sampling implementation.
* The Node check runs the actual inline JavaScript with a minimal DOM. It tests the numerical controls, without rendering a browser. For an optional browser check, install Playwright with Chromium and run `python check_lab.py`. Set `CHROMIUM` to a local Chromium executable if needed. No web service is required by the lab.
* To rebuild the PDF, install `requirements-report.txt`, set `PLEX_DIR` to the directory containing `IBMPlexSans_400Regular.ttf` and `IBMPlexSans_700Bold.ttf`, then run `python paper.py`. The report uses deterministic metadata. Fonts and rendering versions may affect the PDF digest.
* The last command checks the release files, including the report. The repository root also supports `python scripts/check.py`. The historical records and the requests for external reviews of studies 14 and 15 remain separate.

## Where the numbers come from

| Program | Tables in [results](results/) | Interpretation |
|---|---|---|
| [census.cpp](census.cpp) | counts | 95 partitions, 26,441 canonical words and 367,267,840 paired initial states across words and local maps before applying gates |
| [classify.py](classify.py) | gates, summary, draw | Each direction coded as +1, −1 or 0. The draw samples from the positive survivors. |
| [frontier.py](frontier.py) | frontier, half_gates | Gate entries 0, 1, 2 in `gate2` mean probabilities 0, 1/2, 1. Treat gate and partition labels as strings. |
| [interventions.py](interventions.py) | entropy_search, matched, interventions, sampling, persistence, no_refresh | Exact controls, sampling with replacement and persistent heads. `fresh_bits_independent_OR` uses OR with gate 4. `balanced_gap` conditions on floor(q/2) marked lamps. |
| [replay.py](replay.py) and [actuator.py](actuator.py) | replay, actuator | Physical port swaps, replay and replacement of the actual button press |
| [walk.py](walk.py) | walk, walk_bounds | First-passage laws and the minimum advantage over adjacent sizes through 64 buttons |
| [panels.py](panels.py) | channels, channel_pairs, channel_summary | Independent-set counts and random greedy laws in ascending order of size, occupation and time share |
| [trials.py](trials.py) | trials | Four sets of 200,000 particle paths and one correlated 200,000-visit trajectory, after 300 warm-up visits |

For the raw enumeration, `parts` is the ascending concatenation of the nonzero multiplicities at $q\le9$. Canonical words label outputs in order of first appearance. Within each partition every canonical word represents equally many button permutations. For a fixed word let $v,h,t$ count V hits, H hits and joint hits over $n=2^{d+1}$ initial states. The last five raw columns are sums over words of $v,h,t,v^2,vh$. The product terms allow independent starts conditional on that same word. `forcedA` includes half the ties. `Aonly` and `Bonly` retain strict events. Exact probabilities are fractions. Counts of rules or pairs are properties of the chosen classes, without a population sampling interpretation.

## Status

The OR example and matched constructions were known at design time. The [public plan](https://github.com/FrankFMY/genesis-lab/blob/31844b79a6bce661856b16c18359cc2bff089cea/studies/16/PLAN.md) preceded the rule census. The real-gate classification, randomized port swap, actuator substitutions, stochastic packing, persistent variants and particle walk are exploratory extensions. [seeds.txt](seeds.txt) contains the survivor draw seed, then the four walk seeds and the persistent-run seed. The analytic proofs do not depend on these seeds.

Artem Prianishnikov posed the research question and requested the parity control. ChatGPT designed and implemented the experiments, ran the calculations and drafted the arguments and materials. The cross-checks are internal. No independent review or claim of priority. To report a problem, please give the exact table row, rule or proof step and the observed discrepancy.
