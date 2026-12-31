# When the better door wins for the wrong reason

Genesis 15.0 · Methods and proofs · 31 December 2026

**Question.** Does a system choosing the door with more reliably distinguishable future actions have to assign positive value to those options? The following finite model gives a counterexample and a test for telling the mechanisms apart. A second result quantifies partial observation of the two test worlds.

This is an exploratory computational note. Artem Prianishnikov posed the research direction. ChatGPT designed and implemented the experiments and prepared the proofs and text. No external referee has checked them. Priority is unestablished. Each claim below is restricted to its stated model.

## 1. What the doors offer

A door leads to n labelled buttons and n labelled outcomes. Each button is a vertex of a simple cycle of length at least three. Several components are allowed. Each edge represents a different outcome. After choosing a button one of the two incident edges is drawn uniformly. All experiments use fresh independent draws unless a complete list of contacts is given.

A reliable menu is a set of buttons with pairwise disjoint supports. A single observed outcome then identifies its button with certainty within the menu. The largest such size is M. A button can still yield either of two outcomes. Neither the system nor an external decoder is rewarded. M measures one particular type of opportunity.

If the lengths are n_i, the largest menu has size Σ floor(n_i/2). Each choice excludes its neighbours, and taking alternate vertices attains the bound. Thus M = (n − number of odd components)/2. For uniform buttons, all outcomes are uniform. Conditional entropy is one bit for every button. The usual channel capacity equals log₂(n) − 1 since uniform input attains the entropy upper bound. These are familiar distinctions between ordinary channel capacity and zero-error communication, going back to [Shannon](https://homepages.cwi.nl/~schaffne/courses/infcom/2014/Shannon_zeroerror.pdf). In an action-to-observation setting the former is closely related to [empowerment](https://doi.org/10.1109/CEC.2005.1554676).

Throughout the central comparison m ≥ 3 is odd. Door A has a single cycle of length 2m. Door B has two disjoint cycles of length m. They have M equal to m and m−1 respectively. At m=3 both doors have six buttons, six outputs, six pairs of buttons that overlap, and nine pairs that do not. Only A supports a reliable three-button menu.

## 2. A decision problem with incomplete observations

An outside observer sees one of A or B with equal prior probability. Independently and uniformly permute the button and outcome names. A query to a button reveals its full two-element support, unordered. There is no inverse lookup from a known edge to the other button. The observer may choose queries adaptively. This protocol differs from giving a cell network all the links in parallel.

**Proposition.** With k distinct queries the best success probability is 1/2 for k < m. At k=m it equals

$$
P^*(m)=\frac12+\frac{2^{m-1}}{\binom{2m}{m}}.
$$

At least 2m−1 queries are necessary and sufficient for certainty. The single-door result also applies to choosing between two independently relabelled doors, known to be one of each in random order, at the same **total** budget k≤m, and the same threshold for certainty.

### Why these observations reduce to an induced subgraph

Unused button labels are exchangeable at every history. Asking for an already seen support reveals nothing new. The transcript for fresh queries therefore has the law of an ordered sample without replacement. Two queried buttons share exactly one outcome when adjacent. Each missing neighbour contributes a private outcome label to its queried endpoint. The induced graph thus determines the observed incidence structure up to order and outcome names. Conditional on the unlabelled graph type these decorations have the same distribution in both worlds. This argument also allows adaptive algorithms with internal randomness.

A graph's k-deck is the multiset of its induced k-vertex subgraphs up to isomorphism. For k<m the decks here agree by the degree-two result of [West and Spinoza](https://arxiv.org/abs/1609.00284). The mere threshold of deck equality comes from that work. Below is a quantitative calculation at the first discrepancy.

### Signed counts at k=m

Record each path component of size j by a variable x_j. For 0<s<n let P_s(n) count s-subsets of an n-cycle by the product of their path variables. Put P_0(n)=1. A type has c_j runs of size j, with Σjc_j=s and Σc_j=r. Its coefficient is

$$
\frac{n}{r}\frac{r!}{\prod_j c_j!}\binom{n-s-1}{r-1}
=\frac{n}{\prod_j c_j!}\prod_{a=1}^{r-1}(n-s-a).
$$

Mark a run start, order the run sizes and split the n−s omitted sites into r positive gaps. Each unmarked configuration has r choices of start. The right side defines a polynomial even at n=s, where the actual entire cycle is a different object.

For integers u,v>s the same deck theorem gives
$$
P_s(u+v)=\sum_{a=0}^s P_a(u) P_{s-a}(v).
$$
The identity holds polynomially since it holds on an infinite rectangular grid. Set u=v=s=m. In the actual two-cycle deck the two endpoint terms must each be replaced by a whole cycle of size m. Write its type as Z. Thus the signed difference B minus A is 2(Z−P_m(m)). For a path type the signed coefficient is

$$
(-1)^r\frac{2m(r-1)!}{\prod_j c_j!}.
$$

Within each r, absolute counts sum to 2 binom(m,r) since ordered compositions of m into r positive parts number binom(m−1,r−1). Adding the two whole-cycle cards gives L1 difference 2^(m+1). The optimal equal-prior decision picks the more frequent world for the observed type. Its accuracy is one half plus the L1 count divided by four times binom(2m,m). Equivalently, choose B for the whole cycle or for an even number of paths.

For m=3, in order (three isolated vertices, edge plus vertex, path of three, triangle), the counts are (2,12,6,0) and (0,18,0,2). The rule wins 28 out of 40. At k=2m−2 both worlds can show two paths of m−1 vertices. At k=2m−1 only B shows an intact cycle. This proves the certainty threshold.

### Precise scope for an adaptive two-door allocation

At total k≤m a split of positive sizes below m has the same transcript law under both assignments. Conditioning the decision to split on a prefix of the first door cannot help. In a one-door simulation the remaining shorter transcript of the other can be generated independently. Concentrating all m queries attains the displayed optimum. For m<k<2m we report the single-door curve only. Prefix selection makes the general two-door allocation a distinct problem. The certainty threshold still holds, since at k=2m−2 both sides can independently present common transcripts of that length truncated as required. No claim about the full two-door curve is needed for either endpoint.

## 3. No reward in the device

A cell sits on each button of the visible map. Cells whose buttons share an output are connected. In a complete map each cell has two neighbours. Both gates receive the same single pulse at time zero. All other states are zero. Every cell updates synchronously by the same law F(self, sum of neighbours). Zero at a quiescent site stays zero. One designated port per gate is the injection site. A gate emits when that port is in the highest state. Exactly one emitting port selects its door, otherwise the result is a tie. No selection is made during settling. The experimenter specifies the graph access, pulse, timing, port and decoder. No transition reads M, survival, efficiency or a scalar reward. Reversing the detector polarity on both gates reverses every strict answer.

For alphabet size b the table has b(2b−1) entries. All except the first are free. The first free entry is the least significant digit of the rule index in base b. Testing a ring of length n requires a constant port bit from time 4n onward, including the complete eventual cycle. For a common two-door decision use time 4 times the total number of buttons per door. The finite sweep filters for the same parity direction at every tested length, including even versus even and odd versus odd equality. No binary rule among 32 separates the initial pair persistently. Of 4,782,969 ternary laws, 426 emit only on even lengths and 4,700 only on odd lengths for every n from 3 to 20. This is a count under a particular alphabet, gate and prior. It gives no natural frequency of motivation. Two different programs independently enumerate the tables.

### Two draws and extensions beyond the screen

Rows below are ordered by self state 0,1,2. In each row the five digits give the output for neighbour sums 0…4. A star is an unused entry for this one-pulse proof.

| Draw | Rows | Sufficient template |
|---|---|---|
| 4762177 | 01220 / 11122 / 12222 | `012** / 11122 / **222` |
| 4631620 | 01111 / 01220 / 10222 | `011** / 0122* / ***22` |

In the first case ones spread one edge per step in both directions. On an odd cycle the final pair of zeros each sees one active neighbour, so every site ends in state 1. On an even cycle the final solitary zero sees two ones and becomes 2. State 2 spreads through ones and fills the ring at time n. This holds for every n≥3. The second row of templates supplies a reverse mechanism. Until the fronts meet, the activated arc is an alternating string of ones and zeros beginning and ending in one. On even cycles the result alternates forever between the two independent sets, never giving a 2. On odd cycles two adjacent ones meet. The next step creates a block of at least three ones. Interior ones become twos and a boundary of ones expands into the remaining alternating arc. In more detail, for n=2h+1 at time h the adjacent pair of ones is bordered by h−1 zeros and h−1 ones alternating around the remaining arc plus one extra zero. At time h+1 a block of four ones forms if n≥5, with a remaining odd arc starting and ending in zero. At each step thereafter the outer bounding ones persist, their inward neighbours become or stay 2, and the next zeros turn to 1. When one zero remains, it turns to 1, giving three consecutive remaining ones between twos. All become 2 on the next step. For n=3 the triple of ones is immediate at time 2. This describes exactly the updates in the second template. Thus the reverse signal also stabilizes by time n. The two templates certify 81 and 729 labelled rules respectively for arbitrary lengths. They need not exhaust the successful laws.

## 4. Falsification tests

The target M depends on how many components have odd size. The first gate with a single pulse detects whether its sampled component is even. When the port is drawn uniformly from buttons, its success bit has probability equal to the fraction of vertices belonging to even components. Those quantities may disagree. A 13-cycle offers six reliable actions but never signals. Cycles 3+3+3+4 offer five and signal with probability 4/13. When the gates disagree, the weaker set wins here. Even 9 versus 3+6 yields the same M but different signals. The result is a parity cue. See results/mixtures.csv for every pair of integer partitions into parts ≥3 up to 20, at equal weight per pair within each comparison class.

Under a wrong visible map the selected door follows the map. A disconnected cue has zero influence by construction. A second real pulse is stronger. On C(2m) it creates a signal for the first drawn rule exactly when its distance from the original pulse is even, giving m−1 out of 2m−1 sites. On two C(m) it creates a signal exactly when both pulses are in the same component, again m−1 choices. A uniform extra pulse on each door removes the directional asymmetry.

### Starts without a designated source

For rule 4762177 start every site independently at 1 with probability p, zero otherwise. The port is fixed before sampling. In a nonempty binary configuration twos can first arise only at the centre of an odd positive gap of zeros. The outermost one beside each unfilled gap stays one even if its other neighbour is 2, and therefore advances the frontier by one site per step. No 2 can touch a zero. After filling all gaps, any 2 spreads to all sites, otherwise the final state is all ones. The empty configuration stays zero. This argument also bounds settling by 2n.

Let q=1−p. A nonsignalling nonempty configuration tiles the ring by ones and pairs of consecutive zeros in each gap. Let T_0=2, T_1=p and T_n=pT_(n−1)+q²T_(n−2). These are the traces of powers of the symmetric two-by-two matrix with rows (p,q) and (q,0). Its closed walks encode these weighted monomer and dimer tilings. The empty ring is counted twice for even n and never for odd n. Thus the probability of silence is T_n−(−1)^n q^n. For p=1/2 this is (L_n−(−1)^n)/2^n with L_n the Lucas numbers. For odd m the determinant identity gives T_(2m)=T_m²+2q^(2m). The excess in signal probability on C(2m) versus the sampled odd cycle is T_m(1−T_m)+q^m(1−q^m)>0 for 0<p<1. The advantage decays to zero at fixed p as m grows. Independence, a wired topology and the detector remain assumptions.

### Encounter sampling and the causal control

If every button is sampled t times independently and a connection forms only upon observing a shared outcome, a component with any missing edge becomes paths. A single pulse cannot create a 2 on such a path under the first rule. Complete edges require both outcomes of every button to have been seen. The probability of a strict choice for the 2m cycle is (1−2^(1−t))^(2m), with all remaining trials tied. Contact storage is specified.

Passive observations can also be generated by a common cause U which sets the recorded action to U and independently of the actual actuator picks one of U's outcomes. Uniform U gives exactly the same recorded pairs as causal operation. Under forced action the fake panel produces a uniform outcome among 2m. With known support and equal priors, h independent interventions have best accuracy 1−m^(−h)/2. Any off-support observation reveals the fake panel, otherwise the likelihood favours the real one. Without interventions the optimal accuracy is one half.

### Loss of literal guarantees

Add uniform independent output noise with probability e. Both M values drop to one for any positive e. For m equally probable buttons an external best decoder has success (1−e)U/(2m)+e/m, where U is the size of the union of their supports. Each covered output contributes the larger likelihood and each uncovered one only the uniform term. Optimally U is 2m on the long cycle and 2m−1 on the two odd ones. In the latter split m choices into (m−1)/2 and (m+1)/2, covering all but one edge. Perfect coverage would require at least (m+1)/2 per cycle. The performance gap is (1−e)/(2m).

## 5. Relation to previous work and interpretation

[Preference for flexibility](https://www.gsb.stanford.edu/faculty-research/publications/representation-theorem-preference-flexibility), [the instrumental value of choice](https://pubmed.ncbi.nlm.nih.gov/38350251/), [incentives to preserve options under reward distributions](https://arxiv.org/abs/1912.01683), and [ambiguity in inverse reinforcement learning](https://proceedings.neurips.cc/paper/2018/hash/d89a66c7c80a29b1bdbab0f2a1a94af8-Abstract.html) have substantial precedents. None of those results implies that the present system has a motive. Its constructive use is as a negative control for behavioural tests of agency. The quantitative deck calculation is a focused candidate for independent mathematical review. A literature search cannot establish that the identity is new.
