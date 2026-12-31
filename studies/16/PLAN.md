# Genesis 16 · Design before the rule census

31 December 2026 · Research log. The OR example and the matched partitions below were constructed while designing the experiment. This is a prospective plan for the finite screen, not a blinded discovery of the example or a formal preregistration. The underlying reports for 14 and 15 stay unchanged.

## Question and scope

Can a local device favour the room with more future controllable outcomes when there is no reward, no fitness, no mortality, no access to a score and no cycle length to read? Distinguish the existence of behaviour, directional bias under a chosen prior and evidence for a goal within an individual. A strong interpretation would have to survive conflict between what can be probed and what will actually be available.

## Model

A room has q buttons and q lamps. In a context c (uniform from 0 to q−1) the result of a button a is (c + f(a)) mod q. Each context is fixed during a preview. After the room decision, a new context is revealed before the final button can be used. In that future context the number d of different values of f equals the maximum number of actions identifiable without error in one use. It also gives log2(d) bits of conditional channel capacity. The device does not read d or the context label. Only differences of lamp identity within a preview can reach it. The choice is our endpoint. No task of exploiting the selected room is trained.

Represent f by the integer partition of q giving nonempty output multiplicities. One preview arm V visits every button once in uniform random order. Arm H repeats the first button q times. They are copies with the same initial fair bit in the head and the same fair bit at each lamp, independent across lamps. Each receives only the next addressed lamp. At a contact, update the head and that lamp by a common deterministic map on two bits. No information passes between arms during a preview.

A common gate g maps the final ordered head bits to an emission bit per room. A single emitter is chosen. Matched outputs are reported as ties. For a forced choice only, break ties with an independent fair coin. Compare probabilities analytically and retain ties. The researcher specifies input access, the two distinct preview schedules, the duration, common starts and how emission selects a room.

## Planned calculations

1. Enumerate all 256 two-bit maps and all 16 binary gates. At q = 2 through 9 enumerate all partitions and every equality pattern of the random action order with exact weights, plus all relevant fair initial bits. Test on sizes 2 through 5, then 6 through 9 with the same laws. Compare increasing and decreasing directions. Include the 24 reversible maps and the V-only readout.
2. Count strict separation between every pair of different d at fixed q. Also test whether the signal probability depends only on d across sizes. A shared-tape sham feeds the same pre-recorded V trace to both arms, ignoring their button commands. Ask for neutrality between shams and agreement with d = 1. Repeat with independent initial bits in the two arms. Treat counts as conditional on this parameterization.
3. Check the planned positive example. A contact replaces the head with the OR of the two bits and leaves the lamp alone. Emit only on (V,H) = (1,0). Expect (1−2^(1−d))/4. Complement the gate to reverse choices. Test loss of synchrony and removal of the distinct probing schedules.
4. Adversarial comparisons include 9 buttons with multiplicities (4,1,1,1,1,1) and (3,2,2,2), and 27 with (6,6,6,1×9) and (9,2×9). The latter matches entropy and pair-collision probability. Scale by two to make every multiplicity even. Test relabelling and shared vs renewed context. No claim to exclude every computable parity encoding.
5. Seek falsification using the same preview with the context hidden at final use, a post-preview change in the future actuator, and mixtures of d. Compare with the original noisy channel of study 15. Distinguish an active choice from a residence-time effect. Check whether a positive response persists without externally refreshing the bits.
6. Verify with a second implementation on small labelled systems and give standalone checks. Document additional experiments as exploratory. Neither repetition nor a counterexample to one shortcut establishes agency.

## Interpretation

Success on the screen supports a scoped behavioural claim. It cannot certify subjective value. A balanced ensemble, a surrogate signal, a dependence on the observer's wiring, an undetectable change in the future or a transfer failure must be reported even when the matched tests succeed.
