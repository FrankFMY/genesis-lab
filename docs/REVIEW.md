# Independent review

**Status** · Internal reproducibility checks. No independent peer review or priority claim.

[Review packet for studies 14 and 15](../review/README.md) · [Clock comparison](../review/14.md) · [Cycle sampling](../review/15.md) · [Controls](../review/controls.md)

## Source selection with unobserved targets

[Read the paper](../papers/Corroboration.pdf) · [Trace claims to data](../papers/README.md) · [Exact certificate](../studies/23/certificate.py)

1. In Proposition 1, check that the policy never observes the target or any score depending on it. Which minimal extension of the interface separates the two joint laws?
2. In Proposition 2, check that exchangeability conditional on both memory and the target is needed. Compare the upper endpoints with and without that assumption.
3. For Table 4, preserve the pre-query history and the actual decision to consult. Confirm the paired contrast before changing the training process. Recompute the means and intervals from the [512-start records](../studies/23/results/contrast_starts.csv).

## A short mathematical question

Let m ≥ 3 be odd. Randomly relabel the vertices and, independently, the edges of either a cycle on 2m vertices or the union of two m-cycles, with equal priors. A query names a vertex and returns the unordered pair of incident edge names. Inverse lookup by edge is unavailable. After m distinct queries the conjectured optimal success rate, with a proof to check, is

$$
\frac12 + \frac{2^{m-1}}{\binom{2m}{m}}.
$$

[Read the derivation](../studies/15/REVIEW.md) or run [the short certificate](../studies/15/certificate.py). In particular, check the polynomial continuation at the boundary, and whether the signed difference of the two decks is already known. Equality below m follows from [West and Spinoza](https://arxiv.org/abs/1609.00284).

## A separate experimental question

A local rule selects the more capable door on a matched family, then fails under transfer. Identify a different proxy that passes all proposed controls, or a falsifying input for a claimed invariant. In particular, distinguish access to the full visible wiring from access to outcomes through probes. The timing claim applies to a single pulse with synchronous updates.

## How to report a problem

Include the study number, exact commit, command, expected result and observed result. A small input with an explicit trajectory is more useful than a screenshot of a large log. A reference for an earlier proof is welcome. The [pre-edit snapshot](https://github.com/FrankFMY/genesis-lab/tree/613aa9b66ec29bcb3e247429f8b0aec4ccfeb8e5) preserves the original reports and plans. See the [verification instructions](../README.md#reproduce) for the scope of the editorial revision.

## Roles

Artem Prianishnikov posed the research direction and requested the successive falsification tests and publication. ChatGPT developed concrete constructions, wrote and ran code, prepared the mathematical arguments and drafted the materials. The project makes no claim that the human contributor manually implemented or independently verified the generated proofs. Repeated computation in one environment is an internal check.
