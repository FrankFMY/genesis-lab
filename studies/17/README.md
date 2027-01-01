# Genesis 17.0 · Choice bias from reciprocal memory

[English technical note · PDF](../../papers/Genesis-17.pdf) · [Report · RU](Genesis-17-Report.pdf) · [Offline lab · RU](Genesis-17-Lab.html) · [Technical note and proofs](REVIEW.md) · [Original protocol](https://github.com/FrankFMY/genesis-lab/blob/90a1019f279e8274abba7e00bf828e6f636ca3ab/studies/17/PLAN.md) · [Data](results/)

A controller chooses between two equally accessible doors **before** it issues a random command. One door lets the command set its next motor output. The other lets it set an external indicator. Both routes take the same time and transmit one bit. There are no rewards, desired outputs, deaths, selection or unequal exit rates. Only the chosen door leaves a record.

**What appeared?** A small, reversible bias toward control of the next action. **What explains it?** Repeated traces in a provided memory and a shared sign in two internal updates. The sign of the bias was predicted during design. A shared cause can make an ineffective channel more attractive. The evidence does not establish that the controller has acquired a goal of its own.

## Experiment to try

Download the HTML file and open it locally with JavaScript enabled. In section 01, compare decisions 32, 33 and 65. Then select the four equal inputs and add the external source. In section 03, leave the live error at 25% and vary how often the controller reverses an outside suggestion. In section 04, compare what is identifiable with what actually changes the choice. The last panel simulates new trajectories locally. It uses browser randomness, separately from the archived runs.

| Probability of choosing the currently effective motor route | First choice | Last before reversal | First after reversal | Decision 65 |
|---|---:|---:|---:|---:|
| Command and motor output | 50% | 52.3328% | 47.6672% | 52.3328% |
| Four equally treated signals, including a motor copy | 50% | 50.2908% | 49.7092% | 50.2908% |
| Same four signals plus the outside source | 50% | 50% | 50% | 50% |

These are rounded exact probabilities. The first two rows use integer propagation of the distribution of two queues. A symmetry gives the third row for every trial. A queue holds the last four visits to its own tag. At reversal only the tag roles change in row one. In rows two and three only an internal motor selector changes. No reset or forced exploration is used.

The [note](REVIEW.md) proves a strictly positive long-run bias for **every finite queue length of at least two** in the first two models with fresh signs. It separately treats odd monotone responses under balanced sampling. The extension with equal inputs, the general bounds, the nonlinear analysis and the particular repair are exploratory. The [plan](PLAN.md) and [seeds](seeds.txt) predate the first data run.

### Where the interpretation fails

* In a balanced test with four observations per door, a working route with 25% noise gets **247/512** against a perfectly correlated passive route. A private unbiased intervention raises this to **265/512**. The wiring of the routes stays fixed.
* In a separate noiseless test with unknown fixed polarities and a shared sequence of fair interventions, optimal identification reaches **15/16**. The controller's average choice is **67/128**. The two statistics answer different questions.
* In 648 grid comparisons with a genuinely responsive channel, the original rule favours it 344 times, ties 16 times and favours the passive channel 288 times. A deliberately constrained rule gets the direction right in all 648 under independent randomization. That statement concerns the mean choice probability. The maximum individual success probability for this repair and memory length is 54.6875%.

## Reproduction

Run in this directory, without Python optimization flags. The two checks below use only the Python standard library. The standalone certificate reads no stored results. It enumerates both sign encodings, mask contrasts, small intervention schedules and the finite part of the nonlinear proof. The quick check also validates the archived curves, algebra and stationary balance.

```sh
python certificate.py
python run.py --quick
sha256sum -c SHA256SUMS
```

For the full data run use a writable copy with CPython and a C++17 compiler. The recorded environment was CPython 3.12.16 and g++ 14.2.0 on Linux. Set `CXX` to the compiler executable if needed. No network access or third-party Python packages are needed for the data. This command rewrites the CSV files and reruns the checks.

```sh
python run.py --data
sha256sum -c SHA256SUMS
```

To rebuild the presentation separately, use Node.js for the optional JavaScript checks. For the PDF, install [the report dependencies](requirements-report.txt) and set `PLEX_DIR` to a directory containing `IBMPlexSans_400Regular.ttf` and `IBMPlexSans_700Bold.ttf`. The fonts are not bundled as standalone files. Different font files can change rendered bytes.

```sh
python build_lab.py
node check_lab.cjs
python paper.py
```

`python run.py --quick --pdf` checks the existing CSVs and renders the report. The lab test exercises the embedded script in a minimal DOM. It does not check browser layout.

## Data map

CSV headers specify columns. Fractions use exact integer ratios. The short decimal curves and simulation summaries are rounded. Trials are one-based and `prior_visits` counts all preceding decisions. `p_A` follows the initial tag, while `p_self` follows the current assignment.

| Producer | Output in [results/](results/) | Meaning |
|---|---|---|
| [balanced.py](balanced.py) | `effects`, `cues`, `sizes`, `subsets`, `switch` | Trace definitions, tag remapping, alphabets, sampled coordinates and equal-exposure reversal |
| [balanced.py](balanced.py) | `challenge`, `conflict` | Unknown polarities, private interventions and noisy responses |
| [flow.py](flow.py) | `free`, `free_exact`, `frozen` | All 65 decision probabilities, selected rational values and all 16 lifetime tables for both encodings |
| [stationary.py](stationary.py) | `stationary`, `stationary_states` | Bounds, small exact limits and 120 rational state weights at length four |
| [blind.py](blind.py) | `blind`, `blind_free`, `blind_bounds` | Symmetric masking, free histories and stationary bounds. Blank exact entries denote bounds only |
| [nonlinear.py](nonlinear.py) | `nonlinear`, `thresholds` | Extreme threshold sweeps through length 64 and detailed results at four |
| [repair.py](repair.py) | `neutral_tables`, `repair`, `repair_sizes` | Passive neutrality, 729 channel comparisons and table counts by output alphabet |
| [trials.cpp](trials.cpp), [blind.cpp](blind.cpp) | `trials`, `blind_trials` | Counts by condition and step. `causal_switches` counts choices whose motor would flip under a command toggle according to the wiring. It is zero in the override condition |
| [verify.py](verify.py), [paired.cpp](paired.cpp) | `crosscheck`, `paired` | Selected comparisons to exact laws and a separate paired diagnostic for the largest discrepancy |

The ten original runs use the ten recorded seeds in order with `mt19937_64`. The two additional runs flip the high bit of seeds nine and ten. All 12 conditions together give 4 million trajectories of 65 decisions each. We retained the largest discrepancy, 4.036 marginal standard errors at decision 24 of the inverted coding. A post-hoc check uses `mt19937` and the upper 32 bits of seed one for a further million paired trajectories of length 24. These paired runs are outside the four-million total. The [audit](REVIEW.md) describes the dependence and limits.

Artem Prianishnikov posed the research question. ChatGPT designed and implemented the models, ran the computations and prepared the proofs and materials. These are internal checks. No independent review or scientific priority is claimed. Please cite the study number and repository commit when reporting a discrepancy.
