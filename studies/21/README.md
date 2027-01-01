# Genesis 21.0 · Learning to request information for later use

[English technical note · PDF](../../papers/Genesis-21.pdf) · [Report · RU](Genesis-21-Report.pdf) · [Offline lab · RU](Genesis-21-Lab.html) · [Technical note and proofs](REVIEW.md) · [Short certificate](certificate.py)

A system can open one of three lessons. None helps with the current question. Each lesson contains 64 examples of a different machine. One will help with 4,032 future cases whose full combinations have never been shown. Can a system learn to request that lesson before seeing any of the examples, without rewards or penalties?

**Yes in a specified family of tasks.** A network that accumulates co-occurrences can use a present cue to select the relevant lesson through relations observed separately. No return score, prediction error, survival change or instruction about the correct request is supplied. The agent sees examples of machine behaviour. Its coding, memory updates, inputs and readout are designed. The strongest result has a simple time-independent explanation. No claim of spontaneous motivation follows.

## Four experiments

| Study | Question | Result |
|---|---|---|
| 1 · Timing | Can a controller learn where information arrives before the deadline? | 62.07% chose the useful side in late open windows. The current question stayed at chance. Future accuracy was 65.51% against 62.50% under a fair schedule. |
| 2 · Transfer | Can a new request use a chain of relations never observed jointly? | 199 of 512 first choices succeeded. The exact chance with fully balanced memories is 40% against a baseline of 1/3. |
| 3 · Coactivation | Can the controller work without an explicit return test or announcement of the question address? | 484 of 512 first requests succeeded. Both the largest and the smallest cell responses identify the relevant channel. Equalizing cue symbol counts removes the advantage. |
| 4 · New rules | Do the selected examples help on new cases? | Under pairwise balanced exposure, delayed accuracy reached 95.80% against 49.51% for a fair lesson schedule. A two-feature interaction defeated the same rule at 24.67%. |

### What happens when both stages receive random samples?

The same experimental worlds and demonstrations are used within each comparison. This additional analysis followed the principal tests.

| Representation | Learned choice | Fair choice | Paired difference, percentage points |
|---|---:|---:|---:|
| Single active cell | 27.59% | 27.80% | −0.21 [−0.69, +0.28] |
| Four-cell contrast code | 93.42% | 48.80% | +44.62 [+42.68, +46.56] |

These are expected accuracies over held-out objects, with uniform resolution of tied votes. Each world contributes one observation to the descriptive 95% Monte Carlo intervals. The contrast code was supplied by the investigators. Dropping the lesson after selection preserves requests and reduces performance to chance. The coactivation matrix is unchanged by reordering the training glimpses. This limits the interpretation in terms of planning.

## Design history

Each stage was recorded on GitHub before its respective simulations. Later experiments are exploratory and use earlier results.

1. [Timing protocol](PLAN.md) and [random seeds](seeds.txt) · [commit](https://github.com/FrankFMY/genesis-lab/commit/c1174ca9d7d6001c99a11e5f2691b599134b0e98)
2. [Composition through separately learned links](TRANSFER.md) · [commit](https://github.com/FrankFMY/genesis-lab/commit/233a1d95028f382d3eb6d99fe48ba4eae3702a9b)
3. [Coactivation and symmetry prediction](SPREAD.md) · [commit](https://github.com/FrankFMY/genesis-lab/commit/3b12c619f303e3568def4f62d7b7f08a0b81f387)
4. [Generalization across unseen combinations](LESSON.md) · [commit](https://github.com/FrankFMY/genesis-lab/commit/04b27e7b23784207be10138eedabdcfc07fbdb17)

These are project design logs, without external registration. The finite-threshold analysis, independent samples at both stages of the final task, signed coding in that task and extra sensitivity checks are retrospective.

## Reproduce

From this directory, Python 3.12 and the standard library suffice for the quick checks. Run with assertions enabled.

```sh
python certificate.py
python run.py --quick
sha256sum -c SHA256SUMS
```

The first command reads no data files. The quick suite recomputes summaries and theoretical tables, checks balanced responses, replays all 10,240 episodes of one life and independently reconstructs eight ordinary-data worlds per representation. For all 512 worlds per representation use `python audit.py --full`.

For a full rebuild use a writable copy, Python 3.12, a C++17 compiler (default `g++`, override with `CXX`) and optionally Node.js for the offline controls.

```sh
python run.py --data --audit-all
python build_lab.py
node check_lab.cjs
sha256sum -c SHA256SUMS
```

All 19 CSVs were reproduced byte for byte in a fresh directory using GCC 14.2. The independent Python audit compared aggregate scores per world across 12,386,304 held-out predictions for the two ordinary-data encodings. These are internal checks by the same project. For [the HTML](Genesis-21-Lab.html), download and open locally with JavaScript enabled. The Node test exercises the controls using a minimal document without rendering CSS.

The supplied PDF can be read without any dependencies. To regenerate, install [these packages](requirements-report.txt) and set `PLEX_DIR` to the directory containing `IBMPlexSans_400Regular.ttf` and `IBMPlexSans_700Bold.ttf`. Run `python paper.py`. Font binaries may affect the PDF digest.

## Guide to code and results

All data are in [results](results/). World, block and channel numbers start at zero. Seed numbers in the protocols start at one. Summaries give proportions. Intervals use complete worlds.

| Code | Tables | Interpretation |
|---|---|---|
| [lessons.cpp](lessons.cpp) | [starts](results/starts.csv), [blocks](results/blocks.csv), [bins](results/bins.csv), [life](results/life.csv), [paired](results/paired.csv), [effects](results/effects.csv) | Seeds 1–17. Five blocks of 2,048 episodes. The middle block disables timely access. In each block `p0` to `p4` count requests for the designated side on its final 1,024 decisions. The closed reference is the previous timely side. Bins are disjoint. In `life` each three-bit group packs X, C and Y from most to least significant, starting with the current slot in the low group. |
| [transfer.cpp](transfer.cpp), [maps.hpp](maps.hpp) | [transfer](results/transfer.csv), [maps](results/maps.csv), [edges](results/edges.csv) | Seeds 18–22. 192 frozen probes per world. `p_reference` averages the conditional request chance over the three topics. For `closed` the old reference is retained for comparison and no lesson is useful. `broken` substitutes incorrect remote examples. `corrupt` randomizes each training output with probability 1/4. Stage 3 in maps is the alternate final link. |
| [spread.cpp](spread.cpp), [network.hpp](network.hpp) | [spread](results/spread.csv), [waves](results/waves.csv), [glimpses](results/glimpses.csv) | Seeds 23–31. Three cues per world. `p` is the probability averaged over cues before tie breaks. `first` is the first actual request hit. `strict` counts cues where probability exceeded 1/3. Each digit of a link in `glimpses` maps an output channel to its input channel. |
| [objects.cpp](objects.cpp) | [objects](results/objects.csv), [examples](results/examples.csv) | Seed 23 reuses the initial layouts. Seed 32 supplies fresh laws and examples. `hit12` is twelve times the sum of conditional hit probabilities, so divide by `12*n`. `pick` counts relevant requests out of three. Six attributes are packed into a decimal integer, two bits each, first attribute in the low bits. The examples file contains the first world's three actual lessons and separate analyst labels. |
| [theory.py](theory.py) | [stationary](results/stationary.csv), [paths](results/paths.csv), [sensitivity](results/sensitivity.csv) | Exact counting with fractions rounded only for reporting. `naive` substitutes arithmetic mean acceptance, `population` takes unbounded memory. |
| [analyze.py](analyze.py), [verify.py](verify.py), [audit.py](audit.py) | [outcomes](results/outcomes.csv), [paired_effects](results/paired_effects.csv) and [effects](results/effects.csv) | World-level aggregates and paired contrasts, data checks and an alternate implementation using reverse propagation. |

Artem Prianishnikov proposed the research direction and question. ChatGPT designed and implemented the experiments, performed the analysis and drafted the materials. No independent review or scientific priority is claimed.
