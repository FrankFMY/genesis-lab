# Genesis 20.0 · Prospective log

31 December 2026. Recorded before running study 20. This is a public project design log. The examples, expected directions and analytic ideas below informed the design. There has been no outside registration or human-subject experiment.

## Question

[Study 19](https://github.com/FrankFMY/genesis-lab/blob/a4f4dfbb15caa894fd2b4eecf3bdce7af3f25681/studies/19/REVIEW.md) ended with a controller that behaves alike on an empty and a balanced trace. Can an agent learn to spend a scarce observation where it resolves a currently unknown outcome, even when both unaided predictions are exactly fair? Can a change to the agent's own memory reverse this allocation with the external processes held fixed?

Separate three claims. A learned pattern can predict where an observation will help. Its usefulness can depend on what the agent retains. The much stronger claim that the agent identifies the ultimate cause of unpredictable outcomes requires a separate test.

## Apparatus

Use signs ±1. Two ports have fresh independent fair bits B and C each round. Only one optional hint X = BC can be sampled. A future target Y is B up to a fixed random sign per port, or a fresh independent coin. A short internal trace Z contains the key C (K), the answer B up to sign (S), or an independent bit after loss (F). R denotes an independent target with key C retained. Conditions K, S and F use exactly the same external target law. K, R and F all give fair one-bit predictions from Z alone. All pairs among X, Z and Y have the same fair joint law in K and R. Their triples differ. The assignments are hidden. The meter reads predictions without affecting the run.

One request per round. The actor selects a port before using the current signals. It observes Z and X at the selected port and receives that port's delayed sensory Y. No action affects the signals, route, time, future availability, survival or score. No success bit, reward, punishment, error, entropy, information-gain input or loss-based update. Memory is local to the port. Store Y directly at address (Z,X), evicting the oldest of eight slots. The body of 19 supplied a matched gate. We replace its action mechanism and keep the idea of a local sensory trace.

A fair random proposal selects a port. Draw a fair context and two independent uniform addresses X and slots within that context. Empty reads are fresh fair signs. A pulse from each record has sign XY. A match activates the proposed port. On mismatch retry internally, without taking any external sample. This wiring, addressing, timing and ability to store delayed pairs are designed. The actor never calculates prediction accuracy. The rate is expected to favour large squared conditional contrasts. We will derive the implied preference and compare to rewiring, including a mirror and a census of all binary pulse signs on the four address and outcome pairs. The circuit has an inductive bias. Do not equate it with an independently invented motivation.

## Primary series

1. Use 512 unselected starts in each of K versus R, K versus S and K versus F. Hidden roles follow A → B → A by exchanging the two assignments at 4,096 and 8,192 completed rounds. Balance the first side, randomize signs and preserve all memory. In K versus S or F, exchange only the retained signal. Use the first three seeds respectively. No intervention cue. The primary metric is the fraction of requests for K over the final 2,048 rounds of each block, summarized by complete start. Also count how many starts exceed 1/2 in all three late halves. Include adaptation immediately after a switch. Forecast the delayed bit from the trace both with and without the chosen hint before observing Y. Resolve prediction ties fairly. Report the difference from a fair schedule, with its own samples where possible.
2. Run F versus R and S versus R controls. Block memory writes, reverse the winning port, break the shared context, and prevent later use of a hint while leaving acquisition intact. Check a schedule with equal evidence for both ports. Include a literal trace and an alternative implementation of the assay. Additional controls use later seeds, recorded with the results.
3. Isolate an observational equivalence. Without access to the key, even many ordinary observations can fail to separate a lost cue from a fresh random target. Couple the histories exactly. Then enable a diagnostic intervention restoring the key. Test discrimination, including an unknown sign, a role reversal and a return to blocked access. Look for an exact finite-sample limit and compare spontaneous allocation with an explicit ideal observer.

## Planned stress tests and reporting

Study finite trace size and endogenous sampling. Derive the stationary allocation where possible. Test a rare but highly diagnostic cue against a more useful common cue and a harder dependency. Include negative evidence and post-design work as such. Distinguish loss of information in a particular interface from proof of physical randomness. Report which aspects require the supplied wiring. Archive data, code and independent implementation checks. Any stronger post-hoc experiments will be labelled.
