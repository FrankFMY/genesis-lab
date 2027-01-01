# Genesis 23.0 · Source dependence and corroboration without labels

[Main article · PDF](../../papers/Corroboration.pdf) · [English technical note · PDF](../../papers/Genesis-23.pdf) · [Report · RU](Genesis-23-Report.pdf) · [Offline lab · RU](Genesis-23-Lab.html) · [Proofs and results](REVIEW.md) · [Short exact check](certificate.py)

A system gets one request. It can ask an independent instrument, consult a noisy copy of its memory or start a new topic. Neither correctness nor rewards are returned. Both old sources agree with memory with probability **11/16**. Can experience lead the system to seek corroboration even when all of its own records agree?

**Yes, as a learned pattern of requests under specific conditions.** In experiment VI, its three agreeing records are copies of one bit. The controller favours association between repeated observations at a given input. It starts with empty tables. The requested button and the conditions for revising a decision are learned. The available operations, dependence preference, exploration rate, prediction rule and routing are supplied.

| Late result in VI | Weaker memory | Stronger memory |
|---|---:|---:|
| Request the independent instrument | 82.52% | 11.28% |
| Open a new topic | 9.14% | 80.29% |
| Old accuracy before revision | 74.99% | 87.48% |
| Old accuracy after revision | 85.31% | 87.44% |
| Old accuracy after private simulation replaces the instrument | 62.15% | 87.40% |

At the exact same weak-memory check times, a one-step substitution of a fair choice between the two sources gives **80.66%**. The controller's selection gained 4.65 percentage points in the real world and lost 5.79 points in the synthetic world. All 512 starts had this reversal. See the [matched comparison](results/contrast.csv). Each substitution holds the pre-query history fixed.

A synthetic source can preserve all **25,165,824** actions and records. An indistinguishability proof extends to any policy under this interface. The technical note gives a sharp range of possible first-report accuracies, an optimal two-world decision rule, and a separate example where late intervention diagnoses the wiring of the second reading while leaving the first report's origin unidentified. Neither a general truth-seeking motive nor spontaneous invention of a testing mechanism follows.

## Sequence

Each design was committed before its corresponding runs. They form an iterative study. Later tests respond to earlier findings. The last row is a post-hoc replay. The links labelled by seed give the public design history. The seed positions refer to [seeds.txt](seeds.txt), numbered from one.

| Design | Question | Program | Counters | Seeds |
|---|---|---|---|---|
| [I](PLAN.md) | Does a later noisy observation help? | [first](first.cpp) | [CSV](results/first.csv) | [1–2](https://github.com/FrankFMY/genesis-lab/commit/e419e579e5c02017bcc8966cc80eb8e512f9acf9) |
| [II](PAIRS.md) | Can perturbation separate passive twins? | [pairs](pairs.cpp) | [CSV](results/pairs.csv) | [3–4](https://github.com/FrankFMY/genesis-lab/commit/287153c0bb58b508dd30a4014914886cb2c570cf) |
| [III](OPTION.md) | When is a check preferred to something else? | [option](option.cpp) | [CSV](results/option.csv) | [5](https://github.com/FrankFMY/genesis-lab/commit/062a39a849b976e8e7f6f5613ba0fad2244505f7) |
| [IV](MATCH.md) | Can matched reliability and repeat rates be overcome? | [match](match.cpp) | [CSV](results/match.csv) | [6](https://github.com/FrankFMY/genesis-lab/commit/902f094ab47e15fd7b5b7667ede226f88377e66c) |
| [V](ACTIVE.md) | Is an optional intervention selected? | [active](active.cpp) | [CSV](results/active.csv) | [7](https://github.com/FrankFMY/genesis-lab/commit/fe56d7a5d31230c8eefb1715c08f75a018ae207a) |
| [VI](CONSENSUS.md) | Can a unanimous memory be corrected? | [consensus](consensus.cpp) | [CSV](results/consensus.csv) | [8](https://github.com/FrankFMY/genesis-lab/commit/e783c90527c5a5dfc45d97be71f1af483c6600fa) |
| [VI addendum](CONTRAST.md) | Does the choice of source matter at fixed times? | [contrast](contrast.cpp) | [CSV](results/contrast_starts.csv) | [8, replay](https://github.com/FrankFMY/genesis-lab/commit/1ec6e8312c6b3ae506100ca5cfd0ef122702d051) |

## Reproduce

From this directory with Python 3.12. The first three commands use only the standard library and the supplied data. Do not use Python's optimization flag.

```sh
python certificate.py
python verify.py
python run.py --quick
```

The last command includes [a second implementation](audit.py) of the first start in each of the six main conditions. It reconstructs 145,408 consecutive choices and writes, including the diagnostic operation in V and the forecast in VI. These internal checks have a narrower scope than an external replication.

To regenerate all 41 CSVs, use a writable directory and a C++17 compiler (tested with GCC 14.2). The command overwrites local result tables. Use Node.js for the optional offline lab checks. Download the HTML to open it in a browser.

```sh
python run.py --data
python build_lab.py
node check_lab.cjs
sha256sum -c SHA256SUMS
```

The report uses [two packages](requirements-report.txt) and IBM Plex Sans. Set `PLEX_DIR` to the directory containing `IBMPlexSans_400Regular.ttf` and `IBMPlexSans_700Bold.ttf`. Run `python paper.py`. Font versions may change the PDF digest. The Node test exercises all seven panels with a minimal document object, without checking CSS layout.

## Data map

* [Summary](results/summary.csv) and [start-based intervals](results/intervals.csv) are built by [analyze.py](analyze.py). Case 1 means conflict in III–V and weak memory in VI. W,E,N are port shares in the summary, counts in the per-experiment tables. `prior` and `right` are old-answer hits before and after revision, `other` is new-topic accuracy, `joint` uses the old answer alone in I–II, equal weights in III–V and 3:1 in VI. `alternate` uses the swapped target in V. There the button labels remain fixed, so the independent reporter in the swapped world is in column E. `test_W` and analogous summary fields divide tests by visits to that port.
* All 512 starts per condition are retained. The 98 conditions include coupled controls, totalling 1,267,728,384 simulated episodes before the addendum. They do not form that many independent replicates. I uses four blocks of 2,048, II three of 2,048, III a single 16,384, IV and V a single 32,768 and VI three of 8,192 **pairs**. The last half of each block is scored. I omits its third, closed block from the summary. Blocks and starts are zero-based. `_bins` are disjoint windows ending at the reported count. `_starts` give individual runs for the named conditions. In VI, `w0,w1,w2` are W counts and `shadow` is the synthetic hit count at the same decisions. [Contrast](contrast.py) treats `chosen2,W2,E2` as twice the tie-integrated hit counts across all visits, including unchanged N visits.
* I–III log the primary start 0 in `_history`. IV–VI use `_tape` with 128 events per row. Subtract 65 from the character code. The resulting integer is `8*button+message` in IV, `16*button+8*operation+message` in V and `8*button+2*message+forecast` in VI. IV and V log one-based event positions. VI logs zero-based positions. Other analyst fields, including truth, are never input to the controller.
* [Paired histories](results/paired.csv) in II and `_twin` in III–VI compare to the main condition across **all** windows. Action and record counts are separate. [Frozen choices](results/frozen.csv) and `_frozen` in IV–V integrate ties without exploration. Divide `W6,E6,N6` by `6*n`. The V test columns are separate operation propensities for each port under uniform address probing. [Raw cells](results/match_cells.csv) in IV count the original triples before omissions and local recoding, with motor numbers in role order.
* [Exact calculations](theory.py) generate the [fixed-regime prediction](results/stationary.csv), [potential responses](results/latent.csv), [triple laws](results/exact_cells.csv) and [diagnostic bounds](results/limits.csv). [Certificate](certificate.py) uses independent rational calculations. [Verification](verify.py) checks counters, pairings, tables and per-start totals. [Random streams](base.hpp), [FIFO banks](coincidence.hpp), [dependence readout](selector.hpp) and [matched sensors](match.hpp) are shared by the simulators. Seeds 2 and 4 are used for literal draws. Positions above 8 are unused.

Artem Prianishnikov proposed the direction and research question. ChatGPT designed and implemented the experiments, performed the analyses and drafted the materials. This is exploratory work without independent peer review or a claim of priority.
