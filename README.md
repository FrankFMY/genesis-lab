# Genesis Lab

**Author** · [Artem Prianishnikov](https://github.com/FrankFMY)  ·  [Method and tools](README.md#method-and-tools)

**Behaviour and identifiability in finite systems**

[Main paper · PDF](papers/Corroboration.pdf) · [Study index](#study-index) · [Reproduce](#reproduce) · [Review questions](docs/REVIEW.md) · [По-русски](docs/README.ru.md)

Two different mechanisms can produce the same observations. Across 23 computational studies, we ask which interventions distinguish them and what remains unknowable through a specified interface.

## Identical reports, opposite effects of source selection

[Article · 6 pages](papers/Corroboration.pdf) · [Methods and proofs · 8 pages](papers/Genesis-23.pdf) · [Code and data](studies/23/README.md) · [BibTeX](papers/references.bib)

A controller chooses whom to ask for a second reading. In one model the source measures the target. In another it measures a private bit with the same relation to the controller’s memory. **Every adaptive policy sees the same distribution of records in both models.** The value of consulting the source can still change sign.

![In the linked model, selecting the source improves old-target accuracy from 80.66% to 85.31%. In the decoupled model it falls from 67.94% to 62.15%.](papers/comparison.svg)

*Study 23, experiment VI, weak memory.* The comparison keeps each consultation time and the prior history fixed, replacing the chosen source with a fair draw between the two old-topic sources. The differences are measured in percentage points across 512 starts. They describe a one-step replay. Retraining would change the histories. [Recorded contrasts](studies/23/results/contrast.csv) · [Per-start counts](studies/23/results/contrast_starts.csv)

The paper proves the observational equivalence, bounds the compatible accuracies and solves a specified two-model regret problem. The simulation tests one controller whose actions, memory and dependence score were designed in advance. These findings concern finite models. **The manuscripts are working papers awaiting independent review.**

## Other results to examine

| Topic | Result | Evidence |
| --- | --- | --- |
| [Clock memory · 14](papers/Genesis-14.pdf) | The exact emulator needs $5^n$ states for the specified interface, for $n\ge2$. | [Short proof and check](review/14.md) |
| [Cycle sampling · 15](papers/Genesis-15.pdf) | For a cycle of length $2m$ versus two cycles of odd length $m \ge 3$, fewer than $m$ queries leave the observer at chance under uniform relabelling and equal priors. | [Derivation](studies/15/REVIEW.md) · [Check](review/check15.py) |
| [Rehearsal · 22](papers/Genesis-22.pdf) | Blocking a learned rehearsal write at the same decisions reduces accuracy on threatened old topics from 86.35% to 24.93%. | [Protocol and controls](studies/22/README.md) |

[Findings and controls for studies 15–23](docs/FINDINGS.md) · [Three questions for reviewers](review/Genesis-14-15-Review.pdf) · [Project origins](ORIGIN.md#en)

## Study index

Study numbers link to code, data and local instructions. **01–09** are English briefs covering one result each. **10–23** are English technical notes. The original reports and offline laboratories are in Russian. Download each HTML file before opening it locally.

### Observation and control

| Study | English PDF | Russian report | Lab |
| --- | --- | --- | --- |
| [01](studies/01/README.md) | [What an observer can recover from a finite world](papers/Genesis-01.pdf) | [MD](studies/01/Genesis-Report.md) | — |
| [02](studies/02/README.md) | [Return probes with one adversarial error](papers/Genesis-02.pdf) | [MD](studies/02/Genesis-2-Report.md) | [HTML](studies/02/lab.html) |
| [03](studies/03/README.md) | [Finding hidden memory with a finite query budget](papers/Genesis-03.pdf) | [MD](studies/03/Genesis-3-Report.md) | [HTML](studies/03/Genesis-3-Lab.html) |
| [04](studies/04/README.md) | [Allocating a scarce measurement under model uncertainty](papers/Genesis-04.pdf) | [MD](studies/04/Genesis-4-Report.md) | [HTML](studies/04/Genesis-4-Lab.html) |
| [05](studies/05/README.md) | [When periodic prediction displaces observation](papers/Genesis-05.pdf) | [MD](studies/05/Genesis-5-Report.md) | [HTML](studies/05/Genesis-5-Lab.html) |
| [06](studies/06/README.md) | [Unique fixed points under local interventions](papers/Genesis-06.pdf) | [MD](studies/06/Genesis-6-Report.md) | [HTML](studies/06/Genesis-6-Lab.html) |
| [07](studies/07/README.md) | [Separating prediction from control by intervention](papers/Genesis-07.pdf) | [MD](studies/07/Genesis-7-Report.md) | [HTML](studies/07/Genesis-7-Lab.html) |
| [08](studies/08/README.md) | [Stopping rules for repeated readings of a shared trace](papers/Genesis-08.pdf) | [PDF](studies/08/Genesis-8-Final.pdf) | [HTML](studies/08/Genesis-8-Lab.html) |
| [09](studies/09/README.md) | [Random access under a finite memory constraint](papers/Genesis-09.pdf) | [PDF](studies/09/Genesis-9-Report.pdf) | [HTML](studies/09/Genesis-9-Lab.html) |

### Memory and finite dynamics

| Study | English PDF | Russian report | Lab |
| --- | --- | --- | --- |
| [10](studies/10/README.md) | [Persistent records in a binary ring and a branching threshold](papers/Genesis-10.pdf) | [PDF](studies/10/Genesis-10-Report.pdf) | [HTML](studies/10/Genesis-10-Lab.html) |
| [11](studies/11/README.md) | [Local prediction and signal storage in cellular automata](papers/Genesis-11.pdf) | [PDF](studies/11/Genesis-11-Report.pdf) | [HTML](studies/11/Genesis-11-Lab.html) |
| [12](studies/12/README.md) | [Feedback and memory repair in finite systems](papers/Genesis-12.pdf) | [PDF](studies/12/Genesis-12-Report.pdf) | [HTML](studies/12/Genesis-12-Lab.html) |
| [13](studies/13/README.md) | [Changes in recovery after a disturbance](papers/Genesis-13.pdf) | [PDF](studies/13/Genesis-13-Report.pdf) | [HTML](studies/13/Genesis-13-Lab.html) |
| [14](studies/14/README.md) | [State complexity of finite clocks](papers/Genesis-14.pdf) | [PDF](studies/14/Genesis-14-Report.pdf) | [HTML](studies/14/Genesis-14-Lab.html) |
| [15](studies/15/README.md) | [Parity as a proxy for the number of available actions](papers/Genesis-15.pdf) | [PDF](studies/15/Genesis-15-Report.pdf) | [HTML](studies/15/Genesis-15-Lab.html) |

### Choice, learning and revision

| Study | English PDF | Russian report | Lab |
| --- | --- | --- | --- |
| [16](studies/16/README.md) | [First passage and the size of a future action set](papers/Genesis-16.pdf) | [PDF](studies/16/Genesis-16-Report.pdf) | [HTML](studies/16/Genesis-16-Lab.html) |
| [17](studies/17/README.md) | [Choice bias from reciprocal memory](papers/Genesis-17.pdf) | [PDF](studies/17/Genesis-17-Report.pdf) | [HTML](studies/17/Genesis-17-Lab.html) |
| [18](studies/18/README.md) | [When does a controller test its own influence?](papers/Genesis-18.pdf) | [PDF](studies/18/Genesis-18-Report.pdf) | [HTML](studies/18/Genesis-18-Lab.html) |
| [19](studies/19/README.md) | [Revising decisions after unexpected observations](papers/Genesis-19.pdf) | [PDF](studies/19/Genesis-19-Report.pdf) | [HTML](studies/19/Genesis-19-Lab.html) |
| [20](studies/20/README.md) | [Which uncertainties can a finite observer resolve?](papers/Genesis-20.pdf) | [PDF](studies/20/Genesis-20-Report.pdf) | [HTML](studies/20/Genesis-20-Lab.html) |
| [21](studies/21/README.md) | [Learning to request information for later use](papers/Genesis-21.pdf) | [PDF](studies/21/Genesis-21-Report.pdf) | [HTML](studies/21/Genesis-21-Lab.html) |
| [22](studies/22/README.md) | [Rehearsal and the preservation of a learned rule](papers/Genesis-22.pdf) | [PDF](studies/22/Genesis-22-Report.pdf) | [HTML](studies/22/Genesis-22-Lab.html) |
| [23](studies/23/README.md) | [Source dependence and corroboration without labels](papers/Genesis-23.pdf) | [PDF](studies/23/Genesis-23-Report.pdf) | [HTML](studies/23/Genesis-23-Lab.html) |

## Reproduce

From the repository root, start with the exact certificate for study 23. Python 3.12 with assertions enabled and its standard library suffice for these checks.

```sh
python studies/23/certificate.py
python scripts/check.py
python papers/measurements.py --check
python papers/figure.py --check
```

The second command checks the current files of studies 01–14, the frozen protocols of 03 and 04, nine recent manifests and small certificates for studies 14 to 23. The final two commands rebuild the article’s tables and figure coordinates in memory and compare them to the published inputs. See the [English edition](papers/README.md) for PDF checksums and typesetting instructions.

To regenerate the data for study 23, use a fresh writable checkout with a GNU-compatible C++17 compiler. The same command in studies 15 through 22 rebuilds the respective data.

```sh
cd studies/23
python run.py --data
```

To unpack studies 01–14 in their original directory layout, run `python scripts/restore.py --out recovered` from the root. Use a fresh destination. Add `--edition 14` to extract just one study.

**Editorial revision · 1 January 2027.** The current reports for studies 01–15 focus on the experiments. Some plans, documentation, report generators and the study 08 lab were edited as well. The English edition adds publication links to all 23 study guides. The author and tool disclosures have been consolidated. [Study 04](studies/04/README.md) retains the original protocol byte for byte so that its pre-run commitment still holds. The experimental programs, recorded results and packed data are unchanged. For 01–14, [provenance.json](docs/provenance.json) preserves the import hashes and [revisions.json](docs/revisions.json) lists the replacement hashes for the edited files only. To inspect the original wording or recover the original files, use the [pre-edit snapshot](https://github.com/FrankFMY/genesis-lab/tree/613aa9b66ec29bcb3e247429f8b0aec4ccfeb8e5) and run its own restore script.

## Status and citation

The project has no independent peer review and makes no claim of priority. These experiments establish properties of specified finite models.

Please cite the study number, evidence commit and the relevant proposition, figure or table. See [CITATION.cff](CITATION.cff) for the software record and [BibTeX](papers/references.bib) for the article. Corrections, smaller counterexamples and earlier references are especially welcome. See the [review guide](docs/REVIEW.md).

## Method and tools

Artem Prianishnikov directed the research and takes responsibility for all claims. He used ChatGPT to design models and experiments, draft proofs, write and run code, and prepare the analysis, figures and text.

The [reproduction commands](#reproduce) check file integrity, selected calculations and finite certificates. General proofs require mathematical review.

## Licensing

| Material | License |
| --- | --- |
| Source code, including scripts, tests and the code in interactive labs | [MIT](LICENSE) |
| Original writing (including the [origin essay](ORIGIN.md)), reports (including PDFs), figures, tables and project-generated data, where rights apply | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| [Pierre Auger data in study 08](studies/08/ATTRIBUTION.md), including the adapted sample, derivatives and sky map in the report and lab | [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt) |

For a lab or a file that generates a report, the license follows each part. Third-party material retains its own terms. See also the [source of the digitised points in study 09](studies/09/data/README.md).

For project material under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), credit Artem Prianishnikov, link to [Genesis Lab](https://github.com/FrankFMY/genesis-lab) and the license, and indicate any changes. Including the study and commit helps readers find the exact result. See [CITATION.cff](CITATION.cff) for citation details.
