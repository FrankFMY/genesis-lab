# Genesis 11.0 · Three small statements to check

Artem Prianishnikov posed the research direction. ChatGPT designed and implemented the experiments, wrote the arguments and prepared this note. This is exploratory computational research without external peer review or a claim of priority. The running examples can be audited with the standard library alone by executing proof.py.

## 1. A local predictor and a classification

Four successive binary sites are called Q, U, V, Y. All update in parallel. The two middle sites have local Boolean rules f and g, with the index of a truth table entry given by 4 times the left bit plus twice the middle bit plus the right bit. The least significant bit is entry zero. The endpoints can have arbitrary histories. We ask for the raw value of U at t+1 to equal the current Q plus the preceding Q and Y, modulo two. It is an estimate of current Y under persistence of the previous relation. This is a local information delay. Predicting Y at t+2 is separately scored.

**Claim.** Requiring the relation on all histories of the two outer bits and all initial inner bits is equivalent to the following identity on all five binary arguments.

    f(x, f(a,b,c), g(b,c,d)) = x + a + d

Exactly two ordered pairs work, (150,150) and (105,150).

**Argument.** Fix b,c. Flipping a or d changes the output, so the two inner functions must be bijections of their free bits. Write them as a+A and d+B. The values A,B can depend on b,c. As a,d vary, all four combinations of inner outputs occur. Thus f on its entire domain is the parity of its three inputs plus a constant k = A+B. In particular k is independent of b,c. Substitution gives A=b+c+k and B=b+c. This forces g to be parity. Both pairs work by substitution. For k=0 the local memory is U+V. For k=1 it is U+V+1. In either case its next value is Q+Y. The observed U on the next step is Q plus the current memory.

There is a stronger reading under repeated interventions. Even if only a nonempty subset of initial inner states is required to work, arbitrary independent outer inputs reach every inner pair in one step by the same bijection argument. Requiring the full guarantee to persist on every such branch recovers the classification. This argument would fail for a single closed trajectory whose endpoint bits cannot be chosen freely.

Correctness on the near target is equivalent to Q+Y having stayed unchanged since the previous tick. Perfect tracking of a stable relation after one example and failure under alternating relations are the same algebraic effect. No comparator or reward enters this update.

## 2. A scaling construction with a chosen interface

Let h be a power of two including one, and use a homogeneous ring of length 6h with shift S and rule 150, F = I + S + S^(-1), over the two element field. Repeated squaring and S^(6h)=I give

    P = F^(2h) = I + S^(2h) + S^(4h)
    P^2 = P
    F^h P = P

The image consists of spatially 2h-periodic configurations. From any such configuration x select any subset of the h addresses i=0,...,h−1. Set location i to a_i at each selected address. After h ticks the bit at i+h is a_i + x(i) + x(i+h), since F^h is I plus the shifts by h and −h. Location i+3h is still x(i+h). Set that location to b_i. Apply 2h further ticks. The periodic block now contains a_i at i and b_i at i+h, with unselected addresses unchanged. In fact P sends a single flip to the three sites in its column, and P F^h = P. Distinct addresses never overlap at these observation times.

Thus replay of pairs supports parallel last-relation responses with explicit timing and wiring. Supplying a new cue without its partner can damage the old memory. For general h the proof does not cover arbitrary unaligned delays.

**Obstruction.** Any affine binary dynamics with fixed spatial ports, fixed readout time and raw readout, allowing fixed-time replacements by input bits, produces an affine function of those bits. The two-input selector changes its coefficient on a when q changes. No such function can be a perfect selector. Under the uniform test the maximum is 6/8. Conditional on the address, a wrong coefficient vector on the independent data bits gives exactly half correct, and the same vector can coincide with only one requested coordinate. This also proves the upper bound 1/2+1/(2k) for k uniformly addressed independent data bits with address-independent data coefficients. Reading one fixed bit attains it. The statement concerns the fixed affine regime only.

## 3. Closed histories and the alternative explanation

For each of 24 sites the state comprises a signal and eight table bits. A site's next signal uses the current table and three neighboring signals. Each table bit takes the majority of its old value and the corresponding two neighboring values. Initial bits are pseudorandom fair draws. No information flows from signals to tables. There is no externally supplied task signal, schedule, reward or response readout logic inside this dynamics. We designate a predictor and two targets when scoring a history. A candidate must have been absent everywhere as an ordered pair in both directions at time zero. We require stationary tables for the scored phase.

The discovery filter requires all eight triples of current Q, previous Q and previous Y on a full recurrent orbit, and a strict win over the best fixed truth table given current Q and either one of the preceding two signals. The enhanced control compares with any fixed pair of current Q, previous Q, previous Y and Y two ticks back. For the future target it also permits current Y and next Y. A single observed U(t+1) must beat both controls at the same oriented location. Each table gets the empirical majority separately in each bin over the entire orbit. Overlapping positions are not independent. Distinguish winning locations from winning worlds.

An exploratory instance G passed. Two fresh samples of five million worlds each gave one dual win each, H0 and H1. Complementing the observed output instead gave four dual wins in those fresh samples. The test does not show a population preference for accuracy. Retrospective best three-bit tables beat the examples. They can always match the mechanism by using the exact three bits from statement 1. The one-bit state machine comparison in machines.py and proof.py replays fixed histories rather than inserting alternate machines into the dynamics. Several settings encode the same behavior.

| Case | Period | Correct near / pair / triple | Correct future / pair / triple | Starting signals passing both, out of 2^24 |
|---|---:|---:|---:|---:|
| G | 128 | 72 / 71 / 76 | 80 / 78 / 86 | 6,392,796 |
| H0 | 96 | 60 / 57 / 63 | 72 / 63 / 75 | 13,546,352 |
| H1 | 78 | 46 / 45 / 47 | 46 / 45 / 49 | 15,540,224 |

The last column holds the 192 initial structural bits and the observed location fixed. It is an exhaustive conditional count in three selected structures. In G no single site initially had table 150. In H0 and H1 at least one such site existed at time zero but no suitable pair existed. An unselected population claim cannot be obtained by pooling these conditional counts.

**Causal boundary.** If the table field is A and the signals are X, the update has the form (A',X') = (M(A), T(A,X)). Every future table depends only on the present tables. This holds under arbitrary interventions on signals, by induction. Correct predictions cannot help maintain the table structure in this model. Signals can affect their own future and the outer sites. This distinction prevents interpreting prediction alone as evidence of autonomous goals or subjective awareness.

## Literature context

- [Izquierdo, Harvey and Beer](https://users.sussex.ac.uk/~inmanh/IzquierdoHarveyBeerADB2008.pdf) studied associative learning in evolved networks without synaptic plasticity. The present experiments use a different local state space and selection procedure.
- [Babson and Teuscher](https://content.wolfram.com/sites/13/2019/12/28-4-3.pdf) describe cellular automata as reservoirs with a trained readout. Our scored response is one existing site.
- [Pavlic et al.](https://arxiv.org/abs/1405.4070) discuss automata with evolving transition rules. Our majority field is autonomous from the signal field.
- [Lizier, Prokopenko and Zomaya](https://lizier.me/joseph/publications/Lizier-LocalInfoTransfer.pdf) address local information transfer. We measure intervention responses and exact errors without estimating transfer entropy.
- [Kolchinsky and Wolpert](https://arxiv.org/abs/1806.08053) connect semantic information to its causal role for a physical system. A survival benefit has not been demonstrated here.
