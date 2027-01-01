# Genesis 22.0 · Rehearsal and the preservation of a learned rule

[English technical note · PDF](../../papers/Genesis-22.pdf) · [Report · RU](Genesis-22-Report.pdf) · [Offline lab · RU](Genesis-22-Lab.html) · [Technical note and proofs](REVIEW.md) · [Short certificate](certificate.py)

A system has one action. It can rehearse an intact rule on new examples, study a new rule or revisit an old one from an external archive. Its original lesson is always evicted. Only the order of eviction and the question changes. **Can experience teach it to rehearse before the loss, without rewards or penalties?**

Yes, under specific conditions. In the strongest test its choice circuit only ever sees a cue, its own motor, a topic and two of its own subsequent answers to neighbouring questions. The correct future answer is withheld. The system learns to use a supplied rehearsal mechanism. It starts with a preference for statistical dependence, access to examples, a memory architecture, and an exploration rate. These assumptions matter.

| Outcome in the experiment with two internal answers | Estimate |
|---|---:|
| Rehearsal when the old lesson will be gone before the question | 81.86% |
| Rehearsal when the lesson survives until the question | 13.72% |
| Paired difference across 512 starts, descriptive 95% interval | 68.14 points [67.65, 68.63] |
| Early-loss accuracy on the old topic with the learned choices | 86.35% |
| Same old-topic questions and choices with the rehearsal write blocked | 24.93% |
| Accuracy on **all** early-loss questions, learned versus uniform choices | 63.06% versus 49.98% |

All 512 starts showed a positive choice contrast in all three late windows. Immediately after the first hidden reversal just 55 of 512 requested rehearsal under the newly dangerous cue. Adaptation took time. The primary earlier experiment used a single protected register and a simpler coincidence circuit. It obtained 49.53% against 31.15%. Later designs are exploratory.

## Try to break it

1. **Replace a forgotten rule with a coherent fiction.** Internal answer pairs now look exactly the same for real and fabricated rules. Rehearsal falls to 32.96% under threat versus 33.86% when safe.
2. **Shift every rehearsed answer by one symbol.** Choice counts remain identical. Accuracy on the threatened old topic falls to 4.50%. For two specified indistinguishable worlds with fixed decoding the best worst-case accuracy regret is exactly 15/112.
3. **Shuffle the same 3,968 rehearsal objects.** Under raw votes all 512 systems produce a single answer on the 64 reserved probes by generation ten. Centering the votes rescues 99.19% mean accuracy at generation 62 without injected noise. A stronger, explicitly structured decoder tolerates 15 arbitrary corruptions per balanced lesson of 64.
4. **Replace a whole lesson with four answers.** For a known family of 144 rules four fixed probes suffice and three cannot work. [The general counting proof](REVIEW.md) also covers adaptive queries. All 580,032 held-out predictions were correct. Half the possible single-symbol changes silently encode a different rule.

Download the [offline lab](Genesis-22-Lab.html) and open it locally with JavaScript enabled. Its last panel lets you corrupt answers, reconstruct the rule and vary the number of symbols and features. No network calls are needed.

## Design history

Six design notes were committed before their corresponding runs. They are sequential project records. No external preregistration or independent review is claimed.

| Phase | Question | Prior design |
|---|---|---|
| 1 | Is a record protected before its loss? | [Plan](PLAN.md) · [seeds](seeds.txt) · [commit](https://github.com/FrankFMY/genesis-lab/commit/8660279837b2e750634064fe37a8dc7a8de88a07) |
| 2 | Can risk and demand be learned separately? | [Transfer](TRANSFER.md) · [commit](https://github.com/FrankFMY/genesis-lab/commit/f84ae3a65d9d83f573c46090fc6c60a5a8dc3154) |
| 3 | Can the controller reject destructive commands? | [Direction](DIRECTION.md) · [commit](https://github.com/FrankFMY/genesis-lab/commit/d8c9cba5c19844237eb7c7acb3e3f26bcc62bc43) |
| 4 | Can a learned rule survive eviction in ordinary memory? | [Rehearsal](REHEARSAL.md) · [commit](https://github.com/FrankFMY/genesis-lab/commit/9c89ca9cd28d2f66cd18a5bcf841ec143e1314b6) |
| 5 | Is a future answer needed by the controller? | [Two internal views](ECHO.md) · [commit](https://github.com/FrankFMY/genesis-lab/commit/37729b9e3814134761fc573285765e2f8b10f7bc) |
| 6 | Can repeated self-teaching be stabilized? | [Repair](REPAIR.md) · [commit](https://github.com/FrankFMY/genesis-lab/commit/7ac6790763cfea21a8bacc8e49ce1dd5797998a0) |

The four-probe calculation, sharp regret analysis and some auxiliary controls are retrospective. The stated minimality concerns answers to chosen objects under a known class. An interface that can directly transfer parameters is a different problem.

## Reproduce

From this directory use Python 3.12 with assertions enabled. The first command requires no data files. The quick suite requires only the standard library and the supplied data.

```sh
python certificate.py
python run.py --quick
```

For the full simulation use a writable directory and a C++17 compiler (default `g++`, override via `CXX`). Node.js is optional for the interaction tests.

```sh
python run.py --data
python build_lab.py
node check_lab.cjs
sha256sum -c SHA256SUMS
```

The 27 CSVs were regenerated byte for byte in a clean directory with GCC 14.2 and Python 3.12. The alternate Python implementation reproduced 28,672 consecutive decisions and records from the three primary histories, plus all 44 complete-table direction choices. The JavaScript test exercises all six panels in a minimal document without rendering CSS. The PDF uses [these packages](requirements-report.txt) and IBM Plex Sans. Set `PLEX_DIR` to the directory containing `IBMPlexSans_400Regular.ttf` and `IBMPlexSans_700Bold.ttf` and run `python paper.py`. Font binaries may affect the digest.

## Reading the data

Starts, blocks, topics and buttons are zero based. Seed positions are one based. All tables are under [results](results/). No record in an analyst log is accessible to the controller merely by being logged.

* [timing.cpp](timing.cpp), seeds 1–14. [Timing](results/timing.csv), [starts](results/starts.csv), [bins](results/transients.csv), [history](results/history.csv), [coupling](results/coupled.csv). Four blocks of 2,048 cue pairs. Side 0 is early, side 1 late. In block 2 both are late and side 0 retains the previous assignment. Totals use each block's final 1,024 pairs. `survive_P` counts ordinary availability or usable protection, before handling a jammed output that may override ordinary memory. `denied` reuses seed 1.
* [transfer.cpp](transfer.cpp), seeds 15–20. [Per start](results/transfer.csv), [per probe](results/grid.csv), [examples](results/practice.csv), [challenges](results/challenges.csv), [summary](results/transfer_summary.csv). Risk is `h/8`. Demand indices follow permutations of (4,2,1) in the order shown in the source. Divide `optimal6` and command shares by `6*n`. Divide `gain6` by `best6` for fractional gain when defined. Expected accuracy is 1/4 + 3/4 times `(base6+gain6)/(336*n)`. Ties are integrated exactly.
* [direction.cpp](direction.cpp), [response.hpp](response.hpp), seeds 21–23. [Results](results/direction.csv) and [complete examples](results/directional_examples.csv). Depth zero denotes exact frequencies. Divide `success168` by `168*n` and `oracle28` by `28*n`. The example topic is encoded. Role is decoded.
* [rehearsal.cpp](rehearsal.cpp) and [echo.cpp](echo.cpp), seeds 24 and 26 respectively. [Memory](memory.hpp) and [choice](actor.hpp). Each [rehearsal](results/rehearsal.csv) or [echo](results/echo.csv) table has matching `_starts`, `_bins` and `_history` tables. Three blocks of 1,024 cue pairs, final 512 per cue scored. Bins are disjoint, labelled by their last index. `off_P` counts correct old-topic answers after substituting filler for the P write at the same decisions. `off_hits` is the same intervention across all questions. The `missing` condition instead adapts to failed writing. History logs include extra fields for auditing. Only `symbol` enters the controller's local cue and button bank.
* In all three online studies `p0,p1,p2` are **differences in counts** of P requests between sides in the three scored blocks. `late` is the sum of safe P counts. [Summary](results/summary.csv) and [intervals](results/intervals.csv) use proportions. Each interval uses independent starts as units. In the online rule tasks `fair_gap` is descriptive for modes that change demand or sensing, and is used as a matched policy comparison only for the main mode.
* [duration.cpp](duration.cpp), [repair.hpp](repair.hpp), seed 25. [Exhaustive single repetition](results/held_out.csv), [long runs](results/duration.csv), [endpoints](results/endpoints.csv), [repairs](results/repairs.csv). `disabled4` counts hits across all four guesses per object. For long runs `n` counts test questions. `perfect` and `constant` count starts out of 512. These are forced competence tests. [short.py](short.py) and [minimal transfer](results/short.csv) test a different purpose-built reader.
* [analyze.py](analyze.py), [verify.py](verify.py), [audit.py](audit.py), [certificate.py](certificate.py). Summaries, cross-table consistency, separate reimplementation and small exact checks. The study also runs through [the repository check](https://github.com/FrankFMY/genesis-lab/blob/main/scripts/check.py).

Artem Prianishnikov proposed the research direction and question. ChatGPT designed and implemented the experiments, ran the analyses and drafted the materials. Reproduction here is internal to the project. We make no claim of priority.
