# Genesis Lab

**Can a system look as if it values future options without receiving a reward?**

[По-русски](docs/README.ru.md) · [Latest study](studies/23/README.md) · [Mathematical note](studies/23/REVIEW.md) · [Review studies 14 and 15](review/README.md) · [Reproduce](#reproduce) · [How Genesis began](ORIGIN.md#en)

Genesis is a collection of 23 computational studies about inference inside finite worlds. We build mechanisms whose behaviour admits more than one explanation, then look for interventions that separate them. The work is exploratory. The code and the counterexamples are intended for independent checking.

**Open questions for reviewers** · [Clock memory](review/14.md) · [Cycle sampling](review/15.md) · [Behavioural controls](review/controls.md) · [Three-page PDF](review/Genesis-14-15-Review.pdf)

## Genesis 23 · Is another voice another observation?

An instrument and a noisy copy agree with memory equally often. The agent can consult one of them or open a new question. In the weaker memory regime it learned to choose the independent instrument **82.52%** of the time. Old accuracy rose from **74.99% to 85.31%**. A fair choice of source at the same check times gave **80.66%** in a one-step replay.

A private simulation preserved every action and observation while accuracy fell to **62.15%**. The study derives sharp reliability bounds for a fixed observation law and tests how the timing of an intervention changes what it can reveal. The controller received observations without a reward. Its preference for empirical dependence was supplied.

[Six experiments, replay and data](studies/23/README.md) · [Proofs and audit](studies/23/REVIEW.md) · [Russian report](studies/23/Genesis-23-Report.pdf) · [Offline lab](studies/23/Genesis-23-Lab.html) · [Short certificate](studies/23/certificate.py)

## Genesis 22 · Before the memory disappears

A controller gets one action. It can rehearse a rule, study something new or revisit an archive. With only two of its own subsequent answers and the question topic as feedback, it learned to rehearse in **81.86%** of late decisions when the original would be lost before use, versus **13.72%** when safe. Blocking the write at the same decisions reduced threatened old-topic accuracy from **86.35% to 24.93%**.

A coherent fiction can hide forgetting. A consistent shift preserved the choices while reducing old-topic accuracy to 4.50%. The rehearsal operation and a preference for dependence were supplied. A separate counting argument gives the minimum number of answers needed to preserve a restricted family of rules.

[Six designs, code and results](studies/22/README.md) · [Proofs and audit](studies/22/REVIEW.md) · [Russian report](studies/22/Genesis-22-Report.pdf) · [Offline lab](studies/22/Genesis-22-Lab.html) · [Short certificate](studies/22/certificate.py)

## Genesis 21 · A lesson for later

Choose one lesson today, before seeing its contents. None helps with the present question. One can teach a rule for 4,032 new cases. A network that records which signals occurred together selected the relevant lesson in **94.40%** of probes under balanced training. Later accuracy reached **95.80%**, compared with **49.51%** under a fair lesson schedule.

The result depends on the task and the code used to represent observations. With random examples at both stages the initial design lost its advantage. A supplied contrast code restored it. A two-feature rule defeated the original design. The memory is invariant under reordering the training events, so the preference can be explained without a representation of future time.

[Four designs, code and results](studies/21/README.md) · [Proofs and audit](studies/21/REVIEW.md) · [Russian report](studies/21/Genesis-21-Report.pdf) · [Offline lab](studies/21/Genesis-21-Lab.html) · [Short certificate](studies/21/certificate.py)

## Genesis 20 · Where would another observation help?

Two lamps have equally uncertain outcomes. Only one hint can be requested. A controller with empty local records learned to request the informative hint on **65.35%** of late decisions. The exact long-run prediction is **65.37%**. When the failure moved between its own memory channels, it learned to redirect its requests even though the external laws stayed fixed.

In a paired experiment, a lost signal and a random outcome give identical histories for every policy until a backup becomes accessible. A second designed circuit responds to conflicting personal evidence on fresh cases. Its wiring implicitly favours a reduction in squared prediction error. No rewards were supplied. Disconnecting the downstream forecaster left requests unchanged, which limits the interpretation.

[Three designs and results](studies/20/README.md) · [Proofs and audit](studies/20/REVIEW.md) · [Russian report](studies/20/Genesis-20-Report.pdf) · [Offline lab](studies/20/Genesis-20-Lab.html) · [Short certificate](studies/20/certificate.py)

## Genesis 19 · When to reconsider

The same history, 001, calls for three different decisions in three hidden worlds. The worlds have identical stationary frequencies of bits, pairs and triples. In **190 of 192 starts** a controller with a designed memory learned to retain its old position, check both possibilities or adopt the other position according to the current world. It received observations without a score. A separate hidden return test gave **189 of 192** complete passes.

In a different experiment, 43 of one million starts acquired a fixed recursive rule by neutral fixation. The frequency is consistent with chance. A three-state counter can reproduce it exactly while forgetting what it used to believe. The experiments distinguish forms of behaviour and leave subjective doubt open.

[First protocol](studies/19/PLAN.md) · [Second design](studies/19/FOLLOWUP.md) · [Proofs and audit](studies/19/REVIEW.md) · [Russian report](studies/19/Genesis-19-Report.pdf) · [Offline lab](studies/19/Genesis-19-Lab.html) · [Code and data](studies/19/README.md)

## Genesis 18 · When to stop checking

A controller can test a wire, then route its next motor command. It starts with blank action rules and permanently keeps any instruction drawn twice in succession at the same memory state. It gets no reward or answer key. In a restricted binary task, **9 of 200 million** starts acquired a policy that probes, asks again only on an ambiguous reply, and selects the right route after every allowed history. An estimate from chance fixation predicted 8.606.

These policies use 1.75 probes on average for certain control. A schedule whose length is fixed before the replies reaches at most 93.75% at the same mean. The advantage disappears if a working wire can be inverted with probability 1/6. The behaviour is compatible with neutral habit formation. An intrinsic motive remains unestablished.

[Main protocol](studies/18/PLAN.md) · [Follow-up design](studies/18/FOLLOWUP.md) · [Proofs and audit](studies/18/REVIEW.md) · [Russian report](studies/18/Genesis-18-Report.pdf) · [Offline lab](studies/18/Genesis-18-Lab.html) · [Code and data](studies/18/README.md)

## Genesis 17 · Who controls the next action?

Two doors take the same time. Behind one, a fresh command sets the controller’s next action. Behind the other, it sets an external indicator. The controller starts with empty memory, chooses freely and receives no rewards. It picks the first route with probability **52.33%** by decision 32. Swap the roles in secret and the probability falls to **47.67%**, then recovers as the controller gathers new evidence.

A second version treats four signals equally and still shows a small bias. Adding the outside source to the record removes the bias exactly. We prove a positive long-run effect in the two original designs for every finite memory length of at least two records per door. A disconnected imitation sometimes wins against a working channel. The experiment identifies a memory effect and leaves the question of an autonomous goal open.

[Protocol](studies/17/PLAN.md) · [Technical note and proofs](studies/17/REVIEW.md) · [Russian report](studies/17/Genesis-17-Report.pdf) · [Offline lab](studies/17/Genesis-17-Lab.html) · [Code and data](studies/17/README.md)

## Genesis 16 · Choice without an objective

Put 54 buttons behind each door. On one side they lead to 12 distinct lamps, on the other to 10. Every group size is even and the two rooms match on entropy and collision probability. A particle that takes a random wire at every step reaches the first door with probability **1805/3482 ≈ 51.84%**. Give each button its own exit wire and the bias vanishes.

For a common exit weight between zero (excluded) and **4/q** (included), the walk orders every unequal pair in the deterministic model. The uniform constant 4 is sharp. A second device passes a stronger test with two prescribed probes, yet two recordings can imitate it. Neither result establishes a spontaneously formed goal. The original noisy cycle test still defeats both mechanisms.

[Technical note and proofs](studies/16/REVIEW.md) · [Russian report](studies/16/Genesis-16-Report.pdf) · [Offline lab](studies/16/Genesis-16-Lab.html) · [Rebuild the study](studies/16/README.md)

## Genesis 15 · A test you can break

Behind either door there are six buttons and six outcomes. Each button can produce either of its two neighbouring outcomes with equal probability. Which door offers more actions that you can distinguish with certainty from one observed outcome?

![One ring allows three non-overlapping buttons. Two triangles allow only two.](docs/doors.svg)

Of 4,782,969 three-state rules in one fixed family, 426 consistently signal on even components and 4,700 on odd components through length 20. For two randomly selected representatives within these groups, we give arguments for arbitrary lengths. The first rule appears to favour the more capable door. A transfer test with **13 buttons** makes it choose the less capable door whenever it makes a strict choice. Local parity explains the response.

[Read the 14-page report in Russian](studies/15/Genesis-15-Report.pdf) · [Download the offline lab](studies/15/Genesis-15-Lab.html) · [Inspect the smallest check](studies/15/certificate.py)

**The observation limit.** With random labels and equal priors, a query shows both outcomes of one named button. For a cycle of length 2m versus two cycles of odd length m, fewer than m queries leave the observer at chance. At exactly m the optimal accuracy is 1/2 + 2^(m−1) / binom(2m,m). For six buttons this gives 70%. Five queries give certainty. See the [derivation and its dependence on the known deck theorem](studies/15/REVIEW.md).

## Reproduce

Python 3.12 with the standard library suffices for the first two commands.

```sh
python studies/23/certificate.py
python scripts/check.py
```

The second command checks the current files of studies 01–14, nine recent manifests and small certificates for studies 14 to 23. To regenerate the data for study 23, use a writable checkout with a GNU-compatible C++17 compiler. The same command in studies 15 through 22 rebuilds the respective data.

```sh
cd studies/23
python run.py --data
```

To unpack studies 01–14 in their original directory layout, run `python scripts/restore.py --out recovered` from the root. Use a fresh destination. Add `--edition 14` to extract just one study.

**Editorial revision · 1 January 2027.** The current reports for studies 01–15 focus on the experiments. Some plans, documentation, report generators and the study 08 lab were edited as well. The experimental programs, recorded results and packed data are unchanged. For 01–14, [provenance.json](docs/provenance.json) preserves the import hashes and [revisions.json](docs/revisions.json) lists the replacement hashes for the edited files only. To inspect the original wording or recover the original files, use the [pre-edit snapshot](https://github.com/FrankFMY/genesis-lab/tree/613aa9b66ec29bcb3e247429f8b0aec4ccfeb8e5) and run its own restore script.

## Study index

| Study | Question | Report | Offline lab |
|---|---|---|---|
| [01](studies/01/README.md) | What can an observer learn from inside? | [MD](studies/01/Genesis-Report.md) | — |
| [02](studies/02/README.md) | How can a hidden region be detected? | [MD](studies/02/Genesis-2-Report.md) | [HTML](studies/02/lab.html) |
| [03](studies/03/README.md) | Can the observer discover additional memory? | [MD](studies/03/Genesis-3-Report.md) | [HTML](studies/03/Genesis-3-Lab.html) |
| [04](studies/04/README.md) | When should a theory be tested? | [MD](studies/04/Genesis-4-Report.md) | [HTML](studies/04/Genesis-4-Lab.html) |
| [05](studies/05/README.md) | Can a clock replace observation? | [MD](studies/05/Genesis-5-Report.md) | [HTML](studies/05/Genesis-5-Lab.html) |
| [06](studies/06/README.md) | What does causal consistency imply? | [MD](studies/06/Genesis-6-Report.md) | [HTML](studies/06/Genesis-6-Lab.html) |
| [07](studies/07/README.md) | Prediction or intervention? | [MD](studies/07/Genesis-7-Report.md) | [HTML](studies/07/Genesis-7-Lab.html) |
| [08](studies/08/README.md) | When should an investigation stop? | [PDF](studies/08/Genesis-8-Final.pdf) | [HTML](studies/08/Genesis-8-Lab.html) |
| [09](studies/09/README.md) | What can an internal observer identify? | [PDF](studies/09/Genesis-9-Report.pdf) | [HTML](studies/09/Genesis-9-Lab.html) |
| [10](studies/10/README.md) | Can a world record itself? | [PDF](studies/10/Genesis-10-Report.pdf) | [HTML](studies/10/Genesis-10-Lab.html) |
| [11](studies/11/README.md) | How does a local prediction arise? | [PDF](studies/11/Genesis-11-Report.pdf) | [HTML](studies/11/Genesis-11-Lab.html) |
| [12](studies/12/README.md) | What can a system restore? | [PDF](studies/12/Genesis-12-Report.pdf) | [HTML](studies/12/Genesis-12-Lab.html) |
| [13](studies/13/README.md) | Can the restored state change? | [PDF](studies/13/Genesis-13-Report.pdf) | [HTML](studies/13/Genesis-13-Lab.html) |
| [14](studies/14/README.md) | How much memory explains a preference? | [PDF](studies/14/Genesis-14-Report.pdf) | [HTML](studies/14/Genesis-14-Lab.html) |
| [15](studies/15/README.md) | Can parity imitate a preference for future options? | [PDF](studies/15/Genesis-15-Report.pdf) | [HTML](studies/15/Genesis-15-Lab.html) |
| [16](studies/16/README.md) | Can a memoryless system favour more options without testing cycle parity? | [PDF](studies/16/Genesis-16-Report.pdf) | [HTML](studies/16/Genesis-16-Lab.html) |
| [17](studies/17/README.md) | Can a controller learn to favour control over its next action without rewards or faster routes? | [PDF](studies/17/Genesis-17-Report.pdf) | [HTML](studies/17/Genesis-17-Lab.html) |
| [18](studies/18/README.md) | Can a controller learn when to check its own control without a curiosity reward? | [PDF](studies/18/Genesis-18-Report.pdf) | [HTML](studies/18/Genesis-18-Lab.html) |
| [19](studies/19/README.md) | Can a controller learn when to reconsider a decision without rewards or penalties? | [PDF](studies/19/Genesis-19-Report.pdf) | [HTML](studies/19/Genesis-19-Lab.html) |
| [20](studies/20/README.md) | Can an agent learn which uncertainty it can reduce without rewards? | [PDF](studies/20/Genesis-20-Report.pdf) | [HTML](studies/20/Genesis-20-Lab.html) |
| [21](studies/21/README.md) | Can an agent learn to request a lesson useful only later without rewards? | [PDF](studies/21/Genesis-21-Report.pdf) | [HTML](studies/21/Genesis-21-Lab.html) |
| [22](studies/22/README.md) | Can an agent learn to rehearse before forgetting without receiving rewards or the correct future answer? | [PDF](studies/22/Genesis-22-Report.pdf) | [HTML](studies/22/Genesis-22-Lab.html) |
| [23](studies/23/README.md) | Can a system learn to seek independent corroboration without a reward or a truth label? | [PDF](studies/23/Genesis-23-Report.pdf) | [HTML](studies/23/Genesis-23-Lab.html) |

Download the HTML before opening it locally. GitHub's file viewer displays the source.

## Status and contribution record

Artem Prianishnikov set the research direction and requested the successive tests. ChatGPT designed the concrete models, implemented and ran the computations, and drafted the arguments and reports. The project has no independent peer review and makes no claim of priority. These experiments establish properties of specified finite models.

Please cite the study number and commit. Corrections, smaller counterexamples and earlier references are especially welcome. See the [review guide](docs/REVIEW.md).

## Licensing

| Material | License |
| --- | --- |
| Source code, including scripts, tests and the code in interactive labs | [MIT](LICENSE) |
| Original writing (including the [origin essay](ORIGIN.md)), reports (including PDFs), figures, tables and project-generated data, where rights apply | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| [Pierre Auger data in study 08](studies/08/ATTRIBUTION.md), including the adapted sample, derivatives and sky map in the report and lab | [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt) |

For a lab or a file that generates a report, the license follows each part. Third-party material retains its own terms. See also the [source of the digitised points in study 09](studies/09/data/README.md).

For project material under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), credit Artem Prianishnikov, link to [Genesis Lab](https://github.com/FrankFMY/genesis-lab) and the license, and indicate any changes. Including the study and commit helps readers find the exact result. See [CITATION.cff](CITATION.cff) for citation details.
