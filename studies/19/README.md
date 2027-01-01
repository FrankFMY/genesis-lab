# Genesis 19.0 · Revising decisions after unexpected observations

[English technical note · PDF](../../papers/Genesis-19.pdf) · [Report · RU](Genesis-19-Report.pdf) · [Offline lab · RU](Genesis-19-Lab.html) · [Technical note](REVIEW.md) · [Protocol A](PLAN.md) · [Follow-up B](FOLLOWUP.md) · [Data](results/)

A controller has just seen **001**. Should it keep expecting zero, reopen both possibilities or adopt one? Three hidden sources have identical stationary frequencies of every bit, pair and triple. After 001 their chances of another one are **12.5%, 50% and 87.5%**. The controller gets no reward, punishment, grading signal or announcement of a change.

**190 of 192 starts** with a designed associative memory gave the three corresponding responses at the ends of three continuous blocks in different orders. In a separate test the first world returned after another one, with unpredictable block lengths. **189 of 192** passed all three checkpoints. A sum of past observations competes with the current input. The history-dependent values are learned. The opportunity to check both possibilities comes from the circuit. Empty memory and balanced evidence can lead to identical behaviour.

## What was observed

| Question | Finding | Limit |
|---|---|---|
| Can the nine original bodies from study 18 revise unaided? | All fail on inverted live wires | Their old working memory resets |
| Can a recursive rule form through random local fixation? | 43 of one million starts pass, 36 pass a less useful mirror | The latent chance limit is 42.87 per million for either |
| Does the rule remember its old commitment while reconsidering? | A saturating counter exactly realizes the rule | In the middle it has lost that information |
| Can the same event elicit three different responses after experience? | 190 of 192 pass at 001, 186 pass all 24 context checks | This second experiment uses a different, deliberately supplied memory |
| Are broad checks placed usefully? | 92.25% control versus 90.63% with random placement at the same expected rate | One-step comparison at the same sampled histories, late halves of the blocks |

The two experiments have different controllers, worlds, goals of analysis and denominators. Their success percentages are not comparable as a learning curve. Neither establishes subjective doubt.

## Explore the recordings

Download the HTML and open it locally with JavaScript enabled. No server or network is needed.

1. In panel 01 replay all 872 writes to the 001 buffer in start 0. The three end sums are −86, −8 and +94.
2. In panel 02 inspect starts 46 and 60. Both trust a slight imbalance in the unpredictable source. The strength slider changes readout on fixed snapshots.
3. In panel 03 compare 00010 with 11010 on any passing neutral table. Their last three checked replies agree and their final decisions differ.
4. In panel 04 remove transient errors. The comparison with immediate updating changes sign.

## Reproduce

From this directory, in a writable copy, use CPython 3.12. The small certificate is self-contained and reads no result files. Quick verification replays all 79 neutral passes in the variable sources, checks the saved calculations and validates the three-world and return summaries. SHA-256 covers the complete distribution except the manifest itself.

```sh
python certificate.py
python run.py --quick
sha256sum -c SHA256SUMS
```

The following command regenerates the 22 CSVs, including all three million neutral lives, the associative study with controls, the separate audit, stationary simulations and the extra return cohort. It needs a GNU-compatible C++17 compiler and Python's standard library. The recorded environment was Linux, g++ 14.2.0 and CPython 3.12.16. Set `CXX` to the executable if needed. No external data or network are needed. A clean rebuild reproduced all CSVs byte for byte.

```sh
python run.py --data
sha256sum -c SHA256SUMS
```

To regenerate the two presentations use the commands below. The lab test uses Node.js with a minimal DOM. It tests the script logic only. For the PDF, install the two [report dependencies](requirements-report.txt) and set `PLEX_DIR` to the folder containing `IBMPlexSans_400Regular.ttf` and `IBMPlexSans_700Bold.ttf`. Fonts are not bundled. Different versions can change the PDF digest.

```sh
python build_lab.py
node check_lab.cjs
python paper.py
```

## Data dictionary

[Seeds](seeds.txt) initialize C++ `mt19937_64` in file order. The first three are for drift, stable and fast. The following seven are for trace3, trace2, all2, blank, all3, tie0 and noise. The last two are for stationary simulation and return. Each development, associative and return master draws one seed per start. Indexing begins at zero. [Bodies](bodies.csv) is a byte-for-byte copy of the pinned [study 18 replay](https://github.com/FrankFMY/genesis-lab/blob/a37d1c9b1cbd32e80a6edb312d4afa8fe7a786d9/studies/18/results/replay.csv). They are assigned cyclically. The two relative replies do not depend on which original body is used in the matched setup.

| Generator | CSV files in [results](results/) | Interpretation |
|---|---|---|
| [develop.cpp](develop.cpp) | development, fixed, traces | Cumulative completions, number of locked cells at 512, every target history through fixation. The mirror is scored separately |
| [physical.py](physical.py) | motors, replay | All physical combinations and per-life replays. In this neutral replay only, profiles 0,1,2 denote C0,C1,D |
| [census.py](census.py), [certificate.py](certificate.py) | census, windows, general | Graph tests, optimal window ambiguity and exact counts by reachable classes through 20 states |
| [laws.py](laws.py) | stationary, steps | Rational equilibrium fractions and calendar response to a switch and return, single, paired and spaced glitches |
| [association.cpp](association.cpp) | blocks, spontaneous, adjustment | End profiles in binary address order 000–111, table sums, natural contradiction counts in late halves and checkpoint counts. In these files and return, 0,1,2 denote C0,D,C1. World 0,1,2 means I,II,III. Previous world 3 means the initial block |
| [audit.cpp](audit.cpp) | example, budget | Recomputed primary endpoints checked against blocks. Start 0 writes at 001 and late-half risk totals. wrong16 is 16 times the sum of narrow error probabilities. broad_wrong16 restricts that sum to D |
| [confirm.cpp](confirm.cpp) | simulation, return | h16 and e16 give sixteenths. Two million scored episodes per cell, excluding 2,048 burn-in episodes. Separate A–B–A test has 192 new starts |
| [summaries.py](summaries.py) | summary, gain, comparison, binomial, interval | Within-start tests, frozen-strength diagnostic, paired expected rates, fixed-write binomial laws and Wilson intervals |

**Trace decoding.** Read the first six table digits as `M[2q+S]` and the last six as `next[2q+T]`. Interpret each trace character as a base-32 digit from 0–9 and A–V. Its value is `16*P + 8*S + 4*M + j`. Here j is the new state on a check or 3 for a skip. During development T=P whenever observed. The initial q is zero. No trace goes beyond full fixation. The final q at episode 512 is recorded separately.

**Scoring.** The primary B event is the count of whole starts passing the 001 requirement in every block. The symmetric column additionally requires 110. Path includes 000, 001 and 011. Complete includes all eight fully observed contexts in every block. No-test events enter the history as missing. In the noise control, the history and its buffer receive the same independent fair bit at each check. Full-stream controls expose the hidden bit after a skip. The two-position controls merge contexts that share a suffix. The [technical note](REVIEW.md) defines the risk calculation, its domain of validity, and why spontaneous event counts are dependent.

The [original public log](https://github.com/FrankFMY/genesis-lab/blob/e1b0ddc00fedad311bef5d70e9b9bb8f11f584d2/studies/19/PLAN.md) and [second design](https://github.com/FrankFMY/genesis-lab/blob/77bd7446cca7982c804038fdf6117c65a47cd279/studies/19/FOLLOWUP.md) mark separate stages. Artem Prianishnikov posed the research direction and question. ChatGPT designed and implemented the experiments, performed the computations and prepared these materials. Internal reruns and alternative code paths do not constitute independent scientific review. No priority claim is made.
