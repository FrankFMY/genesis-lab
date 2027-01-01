# Genesis 20.0 · Which uncertainties can a finite observer resolve?

[English technical note · PDF](../../papers/Genesis-20.pdf) · [Report · RU](Genesis-20-Report.pdf) · [Offline lab · RU](Genesis-20-Lab.html) · [Technical note and proofs](REVIEW.md) · [Short certificate](certificate.py)

Two lamps have equally uncertain outcomes. Only one hint can be requested per round. Can a controller learn which uncertainty it can reduce without being rewarded for correct predictions?

**A limited yes.** From empty local records the controller learned where a hint would predict the next event. Which hint helped depended on what its own memory retained. In a separate task, forgetting and a fresh random outcome generated identical ordinary observations for every policy. A backup query broke the equivalence. The controller received sensory outcomes, with no grades or changes in survival. Its memory and matching rule were explicitly designed. We do not infer introspection, an independently acquired goal or a test of fundamental randomness.

## Findings

| Test | Result | Interpretation |
|---|---|---|
| Useful hint versus independent noise | 65.35% of late requests went to the useful port, 95% Monte Carlo interval 65.30–65.41% | Exact fixed-regime limit 65.37%. The late share exceeded half in all three windows of all 512 starts. |
| Next-bit accuracy on chosen cases | 82.68% with replay, 74.97% with a fair schedule | Downstream accuracy and request share are different measures. |
| Hide the hint only from the forecaster | Same decisions, 49.99% accuracy | The match preference survives the loss of downstream benefit. |
| Both laws predictable, one working copy corrupted | 65.33–65.43% requests for the intact side, around 50% when writes precede corruption | Timing of the memory record matters. |
| One recoverable copy among four routes | 24.88% of all requests before access, 38.56% after opening, 38.70% after a swap | The diagnostic route is learned, with a baseline of 25%. |
| Fresh personal evidence, revised replay | 59.75% chose the regular colour on conflict, 52.36% on agreement against a random competitor | A supplied frequency-sensitive rule changes the response to private observations. |
| Same regular colour, frozen memories | 57.36% conditional share for conflict, versus 50.01% on the noise placebo | A matched intervention on one personal signal. |
| Counterexample | First rule chose the lower-gain rare hint 61.01% of the time | Diagnostic strength can be mistaken for useful information. |

**Sharp boundary.** With access closed and equal priors, no length of ordinary history can distinguish the paired mechanisms from a fresh start. With diagnostic access and unknown polarity the optimal classification error after $n\ge1$ reads is $2^{-n}$. This ideal-observer result concerns a separate classification task. [Read the proof and exact sampling analysis](REVIEW.md).

## Design history

1. [Primary protocol and seeds](https://github.com/FrankFMY/genesis-lab/commit/1198cab08628f20f6a5892462b0ebc8edc68709d) · [Local text](PLAN.md)
2. [Backup and retrieval design](https://github.com/FrankFMY/genesis-lab/commit/37140d9bc206761d4aa58fb20cf7e2dae1b2f1ee) · [Local text](FOLLOWUP.md)
3. [Private-evidence extension](https://github.com/FrankFMY/genesis-lab/commit/b5e7357d25aa7fb8229dee45a57fe5f3dcec9074) · [Local text](WITNESSES.md)

These are public design records before their respective runs. The later studies respond to earlier findings. The rare-input comparison, extra-context tests and exact finite calibration analysis are exploratory. Each controller learns local statistics through memory writes. The second assembly was designed by the investigators after limitations of the first became apparent.

## Reproduce

Run from the directory containing this file. For a quick audit, Python 3.12 with the standard library suffices. Keep assertions enabled.

```sh
python certificate.py
python run.py --quick
sha256sum -c SHA256SUMS
```

The first command reads no archive data. The second checks the tables and replays all 16,468 internal proposals from one complete recorded life. For the full computation use a writable copy with a C++17 compiler (default `g++`, override with `CXX`).

```sh
python run.py --data
python build_lab.py
node check_lab.cjs
sha256sum -c SHA256SUMS
```

This regenerates the 28 CSV files and the offline HTML. The Node test exercises the JavaScript using a minimal document. To explore manually, download the HTML and open it locally with JavaScript enabled. Turn off hint use in section 01, change access in 04, and switch between replay rules in 06. No network connection is needed.

Optional PDF rendering uses [the pinned Python packages](requirements-report.txt) and IBM Plex Sans. Set `PLEX_DIR` to a directory with `IBMPlexSans_400Regular.ttf` and `IBMPlexSans_700Bold.ttf`. Run `python run.py --quick --pdf` from the study directory with those dependencies installed. Rendering with different font binaries can change the PDF digest. The distributed PDF is included in the manifest.

## Map of the data

All tables are under [results](results/). IDs and block indices start at zero. Seed indices start at one in [seeds.txt](seeds.txt). Each condition uses 512 starts unless specified. In primary and recovery studies the last 2,048 of 4,096 decisions are scored per block. Time tables have disjoint bins ending at 1, 2, 4, 8, …, 4,096. Columns `base_hits` and `hint_hits` count correct unaided and post-request forecasts on the selected cases. Summaries give proportions.

| Inputs and code | Files | Reading guide |
|---|---|---|
| [actor.cpp](actor.cpp), seeds 1–12 | [summary](results/summary.csv), [late](results/late.csv), [curve](results/curve.csv), [controls](results/controls.csv), lives_KR, lives_KS, lives_KF | First role means K, F in FR, or S in SR. K needs the hint, R is noise, S already retains the answer up to polarity, F has lost the key. `all_three` counts starts over half in each window. `denied` reuses seed 1. |
| [audit.cpp](audit.cpp), [verify.py](verify.py) | [audit](results/audit.csv), [tape](results/tape.csv) | A second implementation checks 4,608 block summaries and one 12,288-round KS trace. The six packed bits give port, context, hint, outcome, unaided and aided prediction, most significant first. Each three hex digits encode one proposal. |
| [recovery.cpp](recovery.cpp), seeds 13–14 | [repair](results/repair.csv), [internal](results/internal.csv), [coupling](results/coupling.csv), [transient](results/transient.csv), [recovery_summary](results/recovery_summary.csv) | `port` counts choices of the recoverable or intact side, `route` counts its backup in free mode and its sole action otherwise. `mean` summarizes route share. Paired clones restart from the same state on entry to each closed period. |
| [witness.cpp](witness.cpp), seeds 15–18 | cells_echo, cells_linked, cells_equal, cells_reverse, [witness_choices](results/witness_choices.csv), [ordinary](results/ordinary.csv), [private](results/private.csv) | Eight addresses per start. XOR colour with ID parity and private address with flip for analyst labels. `n00` through `n11` count last 64 hint-outcome pairs. `ordinary` uses actual decisions, `private` evaluates frozen tables. |
| [stress.cpp](stress.cpp), seeds 19–23 | [stress](results/stress.csv), [predicted](results/predicted.csv) | Separate integrated-rate sampler, 256 starts per condition, last half of 32,768 rounds. Divide `pick0` by `rounds`. |
| [theory.py](theory.py), [analysis20.py](analysis20.py) | [stationary](results/stationary.csv), [diagnostic](results/diagnostic.csv), [wiring](results/wiring.csv), [private_law](results/private_law.csv), [rarity](results/rarity.csv) and summary tables above | Exact fractions or rounded analytic values. `diagnostic` reports optimal accuracy, not the controller's performance. `rarity` gives population quantities. |

A second full build in an empty data directory reproduced every CSV byte for byte. All checks are internal. No independent review or scientific priority is claimed. Artem Prianishnikov proposed the direction and the question. ChatGPT designed and implemented the experiments, performed the analyses and prepared the materials.
