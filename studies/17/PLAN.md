# Genesis 17 · Protocol before running the experiments

31 December 2026. A prospective project log. We chose the question, dynamics, statistics and controls. The linear two-update mechanism and its predicted collision effect were worked out while designing this protocol. This is a test of a construction and its failure modes, with no blinded claim of discovery.

## Question

Can a system without rewards come to choose a cue that preserves influence over its own next action? Is that direction robust to erasing the distinction between self and other, to reversing the cues and to breaking causal control while matching the evidence? Separate a learned behavioural bias from a demonstrated goal.

## Equal doors

Two neutral tags appear on randomly assigned sides. The tag is the only pre-choice information. An episode lasts the same number of steps, with no points, loss, fitness, survival, exit race, differential travel, unequal branch multiplicity or competition for time. Once the choice is fixed an internal fair command U and an independent fair source X are generated. In the self room the next internal bit Y is U and an external register Z is X. In the other room Y is X and Z is U. Either bit can have a fixed coding inversion. The system emits Y as its next motor output after a delay. There is no downstream payoff. Intervention on U changes one bit in either room. The two rooms have identical marginal frequencies and entropy of (Y,Z). Y is a minimal, stipulated part of the controller, not an independently discovered self.

## Controller and predictions

Each tag has a FIFO memory of m past local traces, initially padded with zeros of zero response. The primary trace is (U,Y). Trials with (U,Z), (U,X,Y,Z), Y alone and matched populations are controls. For an internal decision draw one uniform random sign table F on the alphabet of traces, shared by the two tags. Let s_j be the average signed response in bank j with denominator m. No sample is evaluated against an outcome target. A uniform provisional tag D and a hidden spin H are updated using independent uniform thresholds. First H takes mean g s_D. Then the final tag spin (A = +1) takes mean g H (s_A − s_B)/2. A random sign g is shared by the two updates, with magnitude one in the primary protocol. The shared feedback is intentional and may itself create a bias. Roles and scores are never passed to the updates. Reversing just one gain, decoupling signs and cutting feedback are explicit controls.

We anticipate an average response proportional to the difference of empirical pair collision probabilities. This could resemble a control preference while measuring repetition. We will also enumerate all 16 binary projections held fixed for the lifetime of a controller. No filtering of successful controllers or projection signs.

## Planned tests

1. Equal numbers of exposures per tag, followed by a fresh decision. Primary case m = 4, binary actions, every coding polarity and tag orientation. Compare initial, informed, reversed and recovered choices. Reverse mappings after calibration and allow 0 through m new observations per tag. Check a fresh location, a cue announcing which tag is active, cue scrambling, stored-history exchange and unseen changes at final use. The tag can signal a later override without any current difference in the physical paths. A random action chosen externally in both rooms removes direct control.
2. Free choice from empty memories, no forced exposure and no selection of histories. Update only the selected tag. Compute the probability of choosing the self tag at trial 33 for m = 4 and its trajectory. Reverse which tag controls the next action after 32 choices, keep all memories, and follow 32 further choices plus one probe. Independently simulate actual local decisions using fixed random seeds. Check frozen projections and recurrent gain controls.
3. Match the number of controllable outputs and vary only the target. Compare local, external and complete traces. Attack the interpretation with a common driver, a constant passive state, a delayed or disconnected output, copied histories, noise, and a binary mapping where control is masked by context. Where possible calculate exact probabilities and check using a second method. Examine an announced change separately from a change the device cannot observe.
4. Quantify whether a controller can be fooled by experience which is observationally identical but differs under independent motor interventions. Look for an analytic generalisation and test a corrective mechanism if warranted. Treat extensions beyond the protocol as exploratory.

## Decision rule

Report all directions and null results. A behavioural pass requires advantage over 1/2 in the balanced and free protocols under both output encodings, neutrality before experience, a change after reassigning the learned tags, recovery with evidence and persistence when the physical side is shuffled. A stronger claim requires discriminating causal control from matched proxies and surviving removal of the architectural asymmetry that could account for the behaviour. A selected successful table, a larger-than-chance proportion alone or a response to an inaccessible change will not establish that claim. The computations are internal checks.
