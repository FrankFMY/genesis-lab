# 14–15 · What does the choice of a door measure?

[Short check](check_controls.py) · [Clock model](../studies/14/REVIEW.md) · [Channel model](../studies/15/REVIEW.md) · [Review protocol](README.md)

**Review question.** Do the controls isolate the proposed shortcuts? Which intervention would best separate sensitivity to attainable outcomes from sensitivity to visible wiring?

Both examples have an externally specified way to turn signals into a choice. The researchers select the family, the test and the readout. Neither transition rule has a reward channel. That observation alone tells us little about the origin of motives. These are deliberately small negative controls.

## 14 · Racing clocks

Four named terminals have a uniformly random strict order of arrival. Each door displays three buttons. One visible branch has three distinct terminals A, B, C. The other repeats D three times. The first pulse to arrive wins. The labels of the earliest terminal are uniform, so the visibly wider branch wins in 18 of 24 orders. If the true downstream wiring is aligned, the actually wider branch wins with probability 3/4. Reverse only the downstream wiring and it wins with probability 1/4. This tests a visible cue. The hidden change has no causal path to the race by construction.

## 15 · Two different notions of control

Each button is a vertex of a disjoint union of cycles. Its two incident edges are equiprobable outputs. With $n$ vertices, all outputs are uniform under uniform inputs, and the conditional entropy is one bit. This attains ordinary one-step channel capacity $\log_2 n-1$ bits for every such graph.

A second quantity M counts the largest set of buttons with disjoint output supports. It asks how many input symbols a decoder can distinguish after one observation with zero error. It equals the sum of the integer parts of half the cycle lengths. M is fragile under full-support noise. It is an external criterion. Neither the cell dynamics nor the gate computes it as a reward.

Each cell uses its own state as row and the sum of two neighbours as column in the table below. Updates are synchronous. Each door receives one initial 1 at an independently uniform vertex. All other states start at 0. Read the initial vertex after $4n$ steps. A 2 emits. The only emitting door wins, with a tie in both remaining cases.

| State / sum | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| 0 | 0 | 1 | 2 | 2 | 0 |
| 1 | 1 | 1 | 1 | 2 | 2 |
| 2 | 1 | 2 | 2 | 2 | 2 |

On the initially tested pair, the two fronts meet at a single cell on the even cycle. This creates a 2 which spreads. An odd cycle settles to ones. The selected rule senses only the parity of the component that received the pulse.

| Sizes behind A and B | M for A and B | A wins | B wins | Tie |
|---|---|---:|---:|---:|
| 6 versus 3 + 3 | 3 and 2 | 1 | 0 | 0 |
| 13 versus 3 + 3 + 3 + 4 | 6 and 5 | 0 | 4/13 | 9/13 |

This transfer failure falsifies the interpretation that the rule generally chooses the larger reliable menu. At a fixed n, the two doors have equal ordinary channel capacity. The experiment provides no evidence of an intrinsic preference for higher empowerment. See [Klyubin, Polani and Nehaniv](https://doi.org/10.1109/CEC.2005.1554676) for the channel-capacity definition.

**A useful objection** would identify a missing causal intervention, a different observable that survives these controls or a mismatch between the intended action channel and the measurement. See [provenance](README.md#provenance).
