# Genesis 10.0 · Two results to audit

Research note, 31 December 2026. Artem Prianishnikov proposed the questions and research direction. ChatGPT designed and implemented these finite models, wrote the arguments and ran both checks. No independent peer review or priority claim.

This document specifies the models independently of the Russian-language report. It separates the deterministic trace theorem from the stochastic branching calculation. The clock coupling is absent in the branching calculation.

## A. A persistent record and a change of period

Let B be a positive power of two and let n = 3B. Work over the binary field on a ring with coordinates 0 through n−1. Let S shift by one place, F = S + S⁻¹, and A = F^B. Squaring repeatedly gives A = S^B + S^(2B), since S^(3B) = I. Consequently A² = A.

For B ticks a binary sequence u enters the origin immediately after each update. Its net contribution from a zero start is

    w = Σ_{i=0}^{B−1} u_i F^(B−1−i) e_0 .

A further B free steps leave Aw. Consider the columns F^a A e_0 for 0 ≤ a < B. The vector A e_0 has ones at B and 2B. The leftmost contribution at age a is at B−a with coefficient one, and neither front wraps. The submatrix at sites 1 through B is triangular after ordering the columns appropriately. Thus Aw determines u uniquely. The window 0 through B−1 has rank B−1. A known initial background and a known phase are required for exact recovery of the ordered input. Every further step rotates the column labels, so the information persists.

For an arbitrary net contribution w, an initial y can obey y = Ay + w exactly when Aw = 0. Necessity follows by applying A and sufficiency follows from y = w. Thus a surviving contribution of a single-port word is incompatible with a B-step return of the receiver. This is a statement about one specified carrier and one return period.

When the drive repeats, the block map L(y) = Ay + w has L²(y) = Ay + Aw + w and L³(y) = L(y). If Aw is nonzero the receiver alternates at block boundaries after at most one block. The joint clock has least period 2B if the source has least period B. For an explicit construction use a second rule-90 ring initialised in three blocks (0,P,P). A period-B solution satisfies F^(B/2) x = S^(3B/2) x for B ≥ 2. A nonzero P prevents this shift from fixing (0,P,P). Since B is a power of two, the source then has least period B. The input u_i is its bit at site j before update i. The two rings run autonomously once coupled. The incidence and the linear addition of the link are stipulated.

For B = 16 the sweep of all 65 536 words and 48 sites gave 3 143 672 cases of period 32, 2 008 of period 16 and 48 of period 1. A control drives 0, B and 2B simultaneously. This multiplies w by I+A, killing its persistent component because A(I+A) = 0. The comparison isolates the role of the coupling geometry. No general statement about thermodynamic or subjective time is inferred.

## B. A finite threshold for unlimited independent branching

Choose P uniformly from 0 to 65 535. Write the low bit first. Initialise a 48-site binary ring with blocks (0,P,P). In each of 16 frames at site j, store the current centre bit as the next bit of the diary H_j(P), low bit first. Each observation for learning is the triple of the left, centre and right bits mapped to the next centre bit. The transition is competent if the combined observations at sites j through j+r−1 modulo 48 contain all eight possible triples. Complete tables yield rule 90 exactly. All other launches fail. The child receives the diary of j only and the complete table. It initialises the same layout with the new word used twice. This is a provided interface and an intentional design choice.

In one mode the diary is used directly. In the other it is replaced by the smallest integer among its rotations. Each parent makes K independent draws of j with replacement. Descendants operate independently and have no capacity bound. Failure contributes zero. If Q maps v to its average over 48 targets, including failures, define the monotone map

    B_K(v) = 1 − (1 − Qv)^K .

Here powers are taken componentwise. Iteration from ones gives the probability of reaching a finite generation, thus a decreasing upper bound on the limit. In a finitely branching tree the limit event is an infinite line of descent. A vector 0 ≤ v ≤ 1 with v ≤ B_K(v) bounds the limit below by induction. All statements about survival are averaged over P, not asserted at every starting state.

For r=1 the least K giving positive average survival is 5. For r=2 or 48 it is 2. Both encodings give these thresholds. For K=2 and r=2 in the fixed phase convention, the bounds are

    559286695754969 / 655360000000000
    559286732640212 / 655360000000000

in increasing order. The interval width is less than 6×10^−8 in probability. For r=1 and K=4 the maximum probability of a successful path of length 16 in the one-attempt model is bounded above by 201138/10^15 in the fixed phase convention. Multiplication by 4^16 still gives a value below 1. This bounds the expected number of descendants uniformly per block. The argument iterates and excludes survival. The same calculation for the other regimes appears in results/bounds_probability.csv.

The two-sided checks are integer inequalities. The lower vector uses S = 10^10, with v_i = u_i/S. Let D = 48S and let a be the sum of child u values for the 48 draws, using zero for failure. The inequality to verify for each i is

    (S − u_i) D^K ≥ S (D − a)^K .

For an upper iterate, average the current integers with upward rounding. Compute the Kth power of the scaled failure probability with downward rounding after each multiplication, then subtract from S. The result is a conservative upper iterate. The verifier audit.cpp reconstructs the transition tables by site, checks every lower coordinate using multiword integer products and computes the upper iterates with 128-bit intermediate products. It also recomputes the extinction blocks and prunes the noncyclic parts of the fixed-site graphs. Execute it without NDEBUG.

With bounded active width C and mandatory replacement, the same stochastic model dies out with probability one for these regimes. From every word at least one path of length at most three ends in failure. In each block of three generations, forcing every parent to draw the next site on such a path on all its attempts has conditional probability at least 48^(−3CK). This bound is positive and uniform. A dormant archive or deliberate site choice would change the argument.

## Known background and scope

Linear cellular automata and pattern replication have a substantial literature. See Martin, Odlyzko and Wolfram, *Algebraic Properties of Cellular Automata*, and Gravner, Gliner and Pelfrey, *Replication in One-Dimensional Cellular Automata*. The survival recursion uses the classical generating-function argument for multitype branching processes. The particular architecture, certificate and coupling above can be checked without assuming any claim of novelty.
