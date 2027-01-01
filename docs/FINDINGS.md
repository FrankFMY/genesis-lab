# Findings and controls · Genesis 15–23

[Main article](../papers/Corroboration.pdf) · [Study index](../README.md#study-index) · [Reproduction](../README.md#reproduce)

These notes describe the experiments in reverse chronological order. Each section gives a result and a control that limits its interpretation. The interactive laboratories are in Russian.

## Genesis 23 · Is another voice another observation?

[English technical note · PDF](../papers/Genesis-23.pdf)

An instrument and a noisy copy agree with memory equally often. The agent can consult one of them or open a new question. In the weaker memory regime it learned to choose the independent instrument **82.52%** of the time. Old accuracy rose from **74.99% to 85.31%**. A fair choice of source at the same check times gave **80.66%** in a one-step replay.

A private simulation preserved every action and observation while accuracy fell to **62.15%**. The study derives sharp reliability bounds for a fixed observation law and tests how the timing of an intervention changes what it can reveal. The controller received observations without a reward. Its preference for empirical dependence was supplied.

[Six experiments, replay and data](../studies/23/README.md) · [Proofs and audit](../studies/23/REVIEW.md) · [Russian report](../studies/23/Genesis-23-Report.pdf) · [Offline lab](../studies/23/Genesis-23-Lab.html) · [Short certificate](../studies/23/certificate.py)

## Genesis 22 · Before the memory disappears

[English technical note · PDF](../papers/Genesis-22.pdf)

A controller gets one action. It can rehearse a rule, study something new or revisit an archive. With only two of its own subsequent answers and the question topic as feedback, it learned to rehearse in **81.86%** of late decisions when the original would be lost before use, versus **13.72%** when safe. Blocking the write at the same decisions reduced threatened old-topic accuracy from **86.35% to 24.93%**.

A coherent fiction can hide forgetting. A consistent shift preserved the choices while reducing old-topic accuracy to 4.50%. The rehearsal operation and a preference for dependence were supplied. A separate counting argument gives the minimum number of answers needed to preserve a restricted family of rules.

[Six designs, code and results](../studies/22/README.md) · [Proofs and audit](../studies/22/REVIEW.md) · [Russian report](../studies/22/Genesis-22-Report.pdf) · [Offline lab](../studies/22/Genesis-22-Lab.html) · [Short certificate](../studies/22/certificate.py)

## Genesis 21 · A lesson for later

[English technical note · PDF](../papers/Genesis-21.pdf)

Choose one lesson today, before seeing its contents. None helps with the present question. One can teach a rule for 4,032 new cases. A network that records which signals occurred together selected the relevant lesson in **94.40%** of probes under balanced training. Later accuracy reached **95.80%**, compared with **49.51%** under a fair lesson schedule.

The result depends on the task and the code used to represent observations. With random examples at both stages the initial design lost its advantage. A supplied contrast code restored it. A two-feature rule defeated the original design. The memory is invariant under reordering the training events, so the preference can be explained without a representation of future time.

[Four designs, code and results](../studies/21/README.md) · [Proofs and audit](../studies/21/REVIEW.md) · [Russian report](../studies/21/Genesis-21-Report.pdf) · [Offline lab](../studies/21/Genesis-21-Lab.html) · [Short certificate](../studies/21/certificate.py)

## Genesis 20 · Where would another observation help?

[English technical note · PDF](../papers/Genesis-20.pdf)

Two lamps have equally uncertain outcomes. Only one hint can be requested. A controller with empty local records learned to request the informative hint on **65.35%** of late decisions. The exact long-run prediction is **65.37%**. When the failure moved between its own memory channels, it learned to redirect its requests even though the external laws stayed fixed.

In a paired experiment, a lost signal and a random outcome give identical histories for every policy until a backup becomes accessible. A second designed circuit responds to conflicting personal evidence on fresh cases. Its wiring implicitly favours a reduction in squared prediction error. No rewards were supplied. Disconnecting the downstream forecaster left requests unchanged, which limits the interpretation.

[Three designs and results](../studies/20/README.md) · [Proofs and audit](../studies/20/REVIEW.md) · [Russian report](../studies/20/Genesis-20-Report.pdf) · [Offline lab](../studies/20/Genesis-20-Lab.html) · [Short certificate](../studies/20/certificate.py)

## Genesis 19 · When to reconsider

[English technical note · PDF](../papers/Genesis-19.pdf)

The same history, 001, calls for three different decisions in three hidden worlds. The worlds have identical stationary frequencies of bits, pairs and triples. In **190 of 192 starts** a controller with a designed memory learned to retain its old position, check both possibilities or adopt the other position according to the current world. It received observations without a score. A separate hidden return test gave **189 of 192** complete passes.

In a different experiment, 43 of one million starts acquired a fixed recursive rule by neutral fixation. The frequency is consistent with chance. A three-state counter can reproduce it exactly while forgetting what it used to believe. The experiments distinguish forms of behaviour and leave subjective doubt open.

[First protocol](../studies/19/PLAN.md) · [Second design](../studies/19/FOLLOWUP.md) · [Proofs and audit](../studies/19/REVIEW.md) · [Russian report](../studies/19/Genesis-19-Report.pdf) · [Offline lab](../studies/19/Genesis-19-Lab.html) · [Code and data](../studies/19/README.md)

## Genesis 18 · When to stop checking

[English technical note · PDF](../papers/Genesis-18.pdf)

A controller can test a wire, then route its next motor command. It starts with blank action rules and permanently keeps any instruction drawn twice in succession at the same memory state. It gets no reward or answer key. In a restricted binary task, **9 of 200 million** starts acquired a policy that probes, asks again only on an ambiguous reply, and selects the right route after every allowed history. An estimate from chance fixation predicted 8.606.

These policies use 1.75 probes on average for certain control. A schedule whose length is fixed before the replies reaches at most 93.75% at the same mean. The advantage disappears if a working wire can be inverted with probability 1/6. The behaviour is compatible with neutral habit formation. An intrinsic motive remains unestablished.

[Main protocol](../studies/18/PLAN.md) · [Follow-up design](../studies/18/FOLLOWUP.md) · [Proofs and audit](../studies/18/REVIEW.md) · [Russian report](../studies/18/Genesis-18-Report.pdf) · [Offline lab](../studies/18/Genesis-18-Lab.html) · [Code and data](../studies/18/README.md)

## Genesis 17 · Who controls the next action?

[English technical note · PDF](../papers/Genesis-17.pdf)

Two doors take the same time. Behind one, a fresh command sets the controller’s next action. Behind the other, it sets an external indicator. The controller starts with empty memory, chooses freely and receives no rewards. It picks the first route with probability **52.33%** by decision 32. Swap the roles in secret and the probability falls to **47.67%**, then recovers as the controller gathers new evidence.

A second version treats four signals equally and still shows a small bias. Adding the outside source to the record removes the bias exactly. We prove a positive long-run effect in the two original designs for every finite memory length of at least two records per door. A disconnected imitation sometimes wins against a working channel. The experiment identifies a memory effect and leaves the question of an autonomous goal open.

[Protocol](../studies/17/PLAN.md) · [Technical note and proofs](../studies/17/REVIEW.md) · [Russian report](../studies/17/Genesis-17-Report.pdf) · [Offline lab](../studies/17/Genesis-17-Lab.html) · [Code and data](../studies/17/README.md)

## Genesis 16 · Choice without an objective

[English technical note · PDF](../papers/Genesis-16.pdf)

Put 54 buttons behind each door. On one side they lead to 12 distinct lamps, on the other to 10. Every group size is even and the two rooms match on entropy and collision probability. A particle that takes a random wire at every step reaches the first door with probability **1805/3482 ≈ 51.84%**. Give each button its own exit wire and the bias vanishes.

For a common exit weight between zero (excluded) and **4/q** (included), the walk orders every unequal pair in the deterministic model. The uniform constant 4 is sharp. A second device passes a stronger test with two prescribed probes, yet two recordings can imitate it. Neither result establishes a spontaneously formed goal. The original noisy cycle test still defeats both mechanisms.

[Technical note and proofs](../studies/16/REVIEW.md) · [Russian report](../studies/16/Genesis-16-Report.pdf) · [Offline lab](../studies/16/Genesis-16-Lab.html) · [Rebuild the study](../studies/16/README.md)

## Genesis 15 · A test you can break

[English technical note · PDF](../papers/Genesis-15.pdf)

Behind either door there are six buttons and six outcomes. Each button can produce either of its two neighbouring outcomes with equal probability. Which door offers more actions that you can distinguish with certainty from one observed outcome?

![One ring allows three non-overlapping buttons. Two triangles allow only two.](../docs/doors.svg)

Of 4,782,969 three-state rules in one fixed family, 426 consistently signal on even components and 4,700 on odd components through length 20. For two randomly selected representatives within these groups, we give arguments for arbitrary lengths. The first rule appears to favour the more capable door. A transfer test with **13 buttons** makes it choose the less capable door whenever it makes a strict choice. Local parity explains the response.

[Read the 14-page report in Russian](../studies/15/Genesis-15-Report.pdf) · [Download the offline lab](../studies/15/Genesis-15-Lab.html) · [Inspect the smallest check](../studies/15/certificate.py)

**The observation limit.** With random labels and equal priors, a query shows both outcomes of one named button. For a cycle of length 2m versus two cycles of odd length m, fewer than m queries leave the observer at chance. At exactly m the optimal accuracy is 1/2 + 2^(m−1) / binom(2m,m). For six buttons this gives 70%. Five queries give certainty. See the [derivation and its dependence on the known deck theorem](../studies/15/REVIEW.md).
