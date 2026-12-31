# Can an unexpected observation reopen a decision?

**Genesis Lab 19.0 · Technical note · 31 December 2026**

[Protocol A](https://github.com/FrankFMY/genesis-lab/blob/e1b0ddc00fedad311bef5d70e9b9bb8f11f584d2/studies/19/PLAN.md) · [Follow-up B](https://github.com/FrankFMY/genesis-lab/blob/77bd7446cca7982c804038fdf6117c65a47cd279/studies/19/FOLLOWUP.md) · [Code and files](README.md) · [Russian report](Genesis-19-Report.pdf)

**Question.** Can a controller reopen a decision after a contradiction, recover from an outlier, and eventually adopt a new interpretation without a teacher or an action score?

**Two answers with different assumptions.** Under neutral fixation, 43 of one million starts acquire the specified recursive behaviour. Its frequency agrees with a chance account. The minimum implementation erases the previous position when it reopens the decision. In a separate experiment with a designed associative memory, 190 of 192 starts respond differently to the same history in all three hidden sources. The trace learns the local statistics. The apparatus supplies the ability to check both possibilities. Neither experiment measures an inner experience, an articulated proposition or a general ability to reason about one's own fallibility.

The first log predates the primary run. The second log records the primary counts and the proposed associative test before running it. These are public project records. The additional symmetry, finite-window, counting, cost, return and sensitivity analyses are exploratory. All checks here are internal.

## 1. What the controller actually does

We transfer the nine fixed controllers from [study 18](https://github.com/FrankFMY/genesis-lab/tree/a37d1c9b1cbd32e80a6edb312d4afa8fe7a786d9/studies/18). They represent nine recorded starts with repeated implementations. They share the behaviour used here. Both working cells start empty every episode. For each probe a fresh fair cue X and a direction d produce a motor command $U=X\oplus d$. The second direction, when requested, is the complement of the first. Let H be a fresh fair bit selecting a live or passive device, independent of all polarity variables. B is the live polarity. In the matched world, with $d_0$ the fixed first direction, the motor output is

$$
Y=\begin{cases}
U\oplus B & H=1,\\
X\oplus 1\oplus d_0\oplus B & H=0.
\end{cases}
$$

The passive wiring is set before any current command and ignores U. It is tailored to the body's first direction. An externally imposed different first direction would invalidate the reduction. Taking the relative reading $Y\oplus U$ gives $S=B\oplus(1-H)$ on the first probe and $T=B$ on the second. Hence S is a fair bit independent of the entire polarity process and past. Conditional on the past, choosing to request T using S cannot select the current value of B.

One bit M is XORed into **both** Y values before the old cells see them. Recording the adjusted relative-to-cue reading in the old ternary cell gives the following identities, checked for all 9 × 64 physical combinations by [physical.py](physical.py).

* The body initiates a second probe iff $M=S$. A mismatch stops on route zero.
* With two probes the route is $R=[S=T]=H$. This equality still holds with an arbitrary fixed passive polarity within the episode, although T may then differ from B.
* After parking, the output copies a new private signal if $R=H$, and copies an external coin otherwise. The observer changes the private signal while holding that coin fixed. The output changes iff $R=H$. This is our control score. The controller receives neither this score nor the post-route observation.

Without the new gate, $M=0$. Every formerly successful body stops on zero on every inverted live episode and subsequently forgets. The successful cases in A and B therefore use additional apparatus. The interface supplies the direction encoding, the complementary motor command, the sampling opportunity and an unusually helpful passive law. The match $S=T$ itself carries control information. Withholding score feedback does not remove this structure.

At a fixed pre-episode memory, clone the system on both possible first replies. C0 checks only on 0, C1 only on 1, D checks on both and N on neither. In this interpretation a narrow policy spends its check where a live wire is predicted. It stops on zero elsewhere. A change to D reopens a previously refused measurement without excluding the old one. This is our operational use of doubt. Identical behaviour can have other explanations.

## 2. A neutral route to a revision policy

The persistent state q starts at 0. Gate entries indexed by $(q,S)$ return M. On a check, a second table indexed by $(q,T)$ sets the next q. A skip leaves q unchanged. Each local cell initially draws its output uniformly on every visit until that address produces the same output on consecutive visits, including visits separated by other addresses. The repeated value becomes permanent. There is no comparison with performance. The dynamics never use a target profile.

We score completed tables against this investigator-specified rule, beginning with C0 at q=0.

| Current profile | Checked 0 | Checked 1 |
|---|---|---|
| C0 | C0 | D |
| D | C0 | C1 |
| C1 | D | C1 |

Both checked bits remain physically possible in each reachable profile over the allowed histories. For example, from C0 an inverted passive episode supplies $S=0,T=1$. The table is tested recursively on both branches. A skip is an identity wherever a skip is possible.

**Counting.** Three output profiles are necessary. At three states each occurs exactly once. The initial label is fixed, leaving two assignments. The gate and all transitions are forced in each. Thus the uniform labelled-table probability is

$$
\frac{2}{4^3 3^6}=\frac{1}{23328}.
$$

The two strings, with six mask bits followed by six ternary transitions in address order, are `000111010212` and `001101022101`. [certificate.py](certificate.py) examines all 46,656 candidates directly. The shorter script 00111, including each intervening profile, accepts 18. The deepest possible first disagreement is at most k checked bits for a k-state candidate. Assign the required profile on first reaching each state by breadth-first search. A collision with an incompatible requirement fails. Any non-colliding assignment whose outgoing edges have all been covered is a bisimulation with the required profiles. A first visit has a simple path of length at most k−1. See [census](results/census.csv).

### A formula for any number of labels

Here k denotes the number of available states. Write $(a,b,c)$ for the sizes of reachable classes C0, C1 and D. For fixed colours the number of ways to fill the transition rows of x, y, z states of the respective classes, targeting the entire coloured set, is

$$
E(x,y,z\mid a,b,c)=a^{x+z}b^{y+z}c^{x+y}.
$$

Let $R(a,b,c)$ count rooted tables on fixed colour classes with all labels reachable. The start label is a specified member of C0. From $E(a,b,c\mid a,b,c)$ subtract, for all positive $i\le a,j\le b,l\le c$ except the full triple, the terms

$$
{a-1\choose i-1}{b\choose j}{c\choose l}R(i,j,l)
E(a-i,b-j,c-l\mid a,b,c).
$$

Indeed the reachable set is unique, closed and contains every colour. Other rows may point anywhere compatible. The count on m specified reachable labels is

$$
A_m=\sum_{a+b+c=m}{m-1\choose a-1}{m-a\choose b}R(a,b,c)
$$

with all class sizes positive. Restore unconstrained unreachable rows to obtain

$$
N_k=\sum_{m=3}^k {k-1\choose m-1}A_m(4k^2)^{k-m}.
$$

This counts passing tables including every possible assignment on unused rows, with denominator $(4k^2)^k$. Direct graph enumeration and the formula give 0, 0, 2 and 438 through k=4. Of the 438, 384 use only three reachable states. Exactly six keep disjoint internal D states according to whether the previous commitment was C0 or C1. The profiles are still identical. See [general counts](results/general.csv). This is a fixed-table census. Full acquisition of every row is a stronger requirement.

### Chance bound and mirror

Presample an independent infinite tape of candidate values per address. The first repeated value exists almost surely and is uniform by relabelling. The latent completed table is therefore uniform even though visits depend on the agent. A three-state pass by any finite age requires a passing latent table. The chance ceiling per start is 1/23,328. It bounds an expectation, not the realized count. In the primary matched world this is also the infinite-age probability.

To see equality, with positive switch rate at most 1/2, almost surely some state occurs infinitely often. Both first signals recur there. Its cells fix and the passing latent gate checks on at least one signal. Either next polarity has conditional probability bounded below by the switch rate. Both checked replies recur, and the two transitions fix. Each final successor then occurs infinitely often. The passing graph is strongly connected. This forces fixation of every row. The same argument applies conditionally on passing tapes because environmental draws are independent. If the polarity never changes from zero, the addresses for T=1 are unreachable.

Exchange the two narrow profiles while preserving the transition graph. Under the coupling $S'=1-S$ and $M'(q,s)=1-M(q,1-s)$ on every gate draw, checks, transitions and fixation times agree. This can be realized by complementing H and keeping B. D remains D. Thus the less useful mirror has the **same formation probability at every age** in the matched world. The coupling does not preserve accuracy. It concerns a population with no score feedback.

| Treatment | Fully fixed | Target | Mirror | Starts |
|---|---:|---:|---:|---:|
| h=1/16 | 164,027 | 43 | 36 | 1,000,000 |
| h=0 | 0 | 0 | 0 | 1,000,000 |
| h=1/2 | 196,970 | 36 | 52 | 1,000,000 |

All starts ran 512 episodes. There was no temporary noise during acquisition. The 95% Wilson interval for the primary proportion is 31.93–57.92 per million. The infinite-age expected count is 42.867. The [79 histories](results/traces.csv) stop at fixation. They independently replay through the physical tables, including all absolute cue choices. Without resetting, the primary end profiles are 17 C0, 25 C1 and one D. All support the same recursive transitions and any two equal checked bits set the indicated commitment. The sampled table's **initial** C0 is a requirement of the test. The once-empty developmental state had no such commitment.

## 3. What the same policy forgets

A saturating counter on −1, 0 and +1 realizes the policy exactly. Increment on checked 1, decrement on checked 0. In the middle, open both tests. The middle has lost the earlier position. In particular 00010 ends in C0 and 11010 in D, from C0. More generally, append the same alternating suffix of any positive length beginning with 0 to 00 and 11. The two resulting profiles differ forever along this continuation. No fixed window of recent checked bits alone suffices on every history.

At independent fair **checked** bits, the chain sampled at those updates has uniform stationary mass on the three profiles. Any adjacent equal pair synchronizes the machine, leaving only two alternating m-bit words ambiguous. Under either word, two starting profiles coalesce and the third has a different image. Thus for $m\ge1$ the minimum profile classification error from the last m checked bits is $2^{1-m}/3$. This is not a bound for other memory structures, a calendar clock, or an observer also recording skips. The time-weighted mass of D is different.

Starting committed and correct, a single transient flip can produce D with probability 1/2 but never the opposite commitment before recovery. Two consecutive flips produce a false commitment with probability 1/2. For a permanent clean switch, time to the first checked contradiction is geometric with mean 2. D then samples the next reply for certain. Mean time through the new commitment is 3 episodes including the switch. [Exact schedules](results/steps.csv) propagate state mass without resetting on return. A stable change and a temporary flip have identical first-episode data. A controller cannot distinguish those two causes at that point.

## 4. An equal-budget boundary

Let P flip between episodes with probability $h\in[0,1/2]$. Independently set $B=P\oplus N$ with $\Pr(N=1)=e\in[0,1/2]$. Use balanced stationary P when comparing fixed polarities. At h=0 this mixes the two possible constant regimes. The development experiment above instead starts at P=0.

Put $k=1-2h$, $z=1-2e$. Write d for the stationary mass of D and w for the mass of aligned narrow states minus the mass of misaligned ones relative to P. A narrow state checks on half the episodes, irrespective of B. Half of narrow mismatches with B generate a checked contradiction and half lose control by skipping. D always checks and resolves on the next answer. Splitting these events gives

$$
4d=1-d-zw,\qquad
w=k\left(\frac{3w+z(1-d)}4+zd\right).
$$

Solving yields the D fraction, second-probe rate p, and control fraction C

$$
d=\frac{4-3k-kz^2}{20-15k+3kz^2},\qquad p=\frac{1+d}{2},\qquad C=1-d.
$$

The mirror achieves $(1+3d)/2$ at the same p. A schedule testing independently with probability p and otherwise stopping on zero obtains $(1+p)/2$. Replacing only the memory write by a fair coin while leaving routing intact gives p=3/5 and C=4/5. Deleting updates from an initial C0 leaves the static rule, with C=3/4 in the balanced matched world.

**Stronger comparator.** A second controller adopts its latest checked bit immediately. It also checks on the normally skipped first signal with probability d. It uses these extra readings. Its total check probability is p, independent of the regime. Its stationary signed alignment is $w_L=kpz/[1-k(1-p)]$. Its error is $(1-d)(1-zw_L)/4$. Subtract d to obtain the advantage of the revision policy in control probability

$$
C-C_L=\frac{(1-5d)\left[d^2+(1+h)d-h\right]}{(1+3d)(2-k+kd)}.
$$

For h and e strictly below 1/2 the sign is the sign of the bracket. At either upper edge both strategies tie. At h=1/16 and e=0 the revision rule attains 18/19 versus 169/178, a small loss. At e=1/8 the result reverses to 89.43% versus 87.64%. These comparisons concern particular benchmarks. Always checking is perfect and uses a larger budget.

[Laws](laws.py) also builds transition matrices directly and solves them with rational arithmetic. The independent passive law of study 18 draws its own fair polarity each episode. Then the second signal on a passive episode is $1-S$ and need not equal B. At h=1/16 and e=0 control drops to 19/22 with second-probe rate 73/110. [Simulation](results/simulation.csv) checks 18 cells of the two physical laws with two million post-burn-in episodes each. The largest of 54 absolute discrepancies from the matrix results is 0.001017. This diagnostic is not an interval estimate.

## 5. B changes the mechanism and the question

Could the *same* agent learn whether the very same surprising sequence calls for persistence, reopening or replacement? We specified a [separate follow-up](FOLLOWUP.md) after seeing the neutral counts. Its controller has a designed memory. It is not a continuation of one of the 43 lives.

### Exogenous sources with identical stationary triples

Keep the matched motor. Replace the regime process with one of three Markov sources of order three. The source advances even when the agent skips. Its state is the last three actual calendar bits abc. Write $v$ for the source parameter. The row gives $\Pr(B_{\rm next}=1\mid abc)$.

| History | I | II | III |
|---|---:|---:|---:|
| 000, 100 | 1/8 | 1/8 | 1/8 |
| 001, 010 | 1/8 | 1/2 | 7/8 |
| 101, 110 | 7/8 | 1/2 | 1/8 |
| 011, 111 | 7/8 | 7/8 | 7/8 |

The parameter v is the 001 row. The invariant distribution in binary order is $(7,1,1,1,1,1,1,7)/20$. To check, shift each triple and append the sampled bit. The two predecessors of 000 carry total weight 8/20 and both emit zero with probability 7/8. The two predecessors of 011 have equal weight 1/20 and their one-probabilities sum to 1. Complementary and remaining outcomes follow by symmetry and normalization. All word probabilities through length three agree at stationarity. Every extension has positive probability. The source starts with this common distribution and continues across block boundaries without reset. **Sampling can induce differences in observed subsequences.** We make the equality claim only for the underlying contiguous calendar bits, not for transcripts after selective checking.

### A signal competing with a trace

There are 27 addresses, the previous three calendar observations from the alphabet {0, 1, missing}. The initial address has three missing positions. Each address has a 128-slot first-in, first-out buffer. At its current address, let W be the sum of stored signed bits $2T-1$, with empty slots worth zero. Use the sign of

$$
W+32(2S-1)
$$

to set M, taking one for positive, zero for negative and S on a tie. After a check, store the signed T at the old address, evicting the oldest item if full. Append T to the address history. After a skip append missing and make no buffer write. No source identity, episode number, reward, post-route outcome, classification error or externally supplied prediction is used.

The readout is narrow C0 for $W<-32$, broad D for $|W|\le32$, and narrow C1 for $W>32$. It is a moving estimate with an **engineered region for reopening**. Its empty state is already broad. Our result concerns learning which histories elicit which responses under changing statistics. It does not show the spontaneous invention of a doubt mechanism. The address length, storage depth, relative coupling, signal polarity, missing symbol and route convention matter. No claim is made that this circuit represents its own uncertainty.

At a complete address abc the genuine context is known. Conditional on it and the entire past, the check decision depends on S, which is independent of the new B. Thus under one persistent source the checked values at that complete address have the row probability, even with adaptive choice. Every complete context is checked infinitely often almost surely under a fixed source, since every required bit has probability at least 1/8 and each probe has probability at least 1/2. At exactly 128 such writes, the number of ones is binomial. For row probability 1/2,

$$
\Pr(D)=2^{-128}\sum_{j=48}^{80}{128\choose j}=0.99662581498\ldots
$$

For 1/8, C0 has probability greater than 0.999999999999. These [fixed-write calculations](results/binomial.csv) need not describe a snapshot at a fixed calendar time. The duration of a trace before its next update depends on the policy. Histories with gaps also mix true contexts. This argument supplies a direct frequency-based explanation for the result.

### What changed within the same starts?

Each start saw three blocks of 65,536 episodes with no reset. All six orders had 32 starts each. At each end we cloned the controller on each complete context and both possible S values, without modifying its future. The target was C0, D, C1 for low, equal and high one-probabilities respectively. The primary event for one start requires three correct end profiles for 001. Sources I and III gave 192/192 each. Source II gave 190/192. The two misses, IDs 46 and 60, ended at +36 and +34. Both chose C1. The 95% Wilson interval for the 190/192 complete-start fraction is 96.28–99.71%. It describes Monte Carlo variation conditional on this setup.

| Access / intervention | Primary 001 | Both 001 and 110 | All 24 |
|---|---:|---:|---:|
| Own probes, last three | 190 | 189 | 186 |
| Own probes, last two | 0 | 0 | 0 |
| Full stream, last two | 1 | 0 | 0 |
| Block writes to the trace | 0 | 0 | 0 |
| Full stream, last three | 191 | 190 | 187 |
| Remove current signal, break ties to zero | 0 | 0 | 0 |
| Feed random bits to history and buffer on checks | 0 | 0 | 0 |

All rows have 192 starts with distinct random streams. In full-stream controls, an observer supplies the missing bit after a skip. Short contexts conflate 001 and 101. Their true complete-data conditional one-probability after 01 is 1/2 in all three worlds. A short controller with missing markers can receive an indirect selection cue. The observed failure of this specific trace does not prove a lower bound for arbitrary agents. With writes blocked the policy always checks and obtains perfect control, at the highest probe count.

In naturally visited late episodes we separately counted a narrow C0 at the complete 000 address followed by a checked 1. The very next profile at 001 is measured before the next reply. In source I all 20,497 such events retained C0. In source II, 21,230 of 21,424 opened D and 97 each chose a narrow profile. In source III all 19,312 chose C1. These repeated events are dependent and do not augment the independent sample size. [Both directions](results/spontaneous.csv) are archived. The primary analysis uses whole starts.

### Slow adaptation and a separate return test

Of the 64 direct transitions I → III, 59 controllers were still C0 after 8,192 new episodes. At 16,384 only 15 had reached C1, while 48 were broad. At 32,768 all 64 had reached C1. The [curves](results/adjustment.csv) measure occupancy at checkpoints, not first-passage times. A single correct endpoint can hide substantial inertia.

A separate, post-design cohort of 192 starts received A → B → A with 32 replicates of each distinct ordered pair and independent block lengths uniform from 32,768 through 65,535. Of these, 189 passed all three 001 checks, 188 also passed 110, and 190 passed the return endpoint alone. Adjusting the signal strength on the original end traces gives 159 primary passes at 16, 190 at 32 and 192 at 48 and 64. These are frozen readouts. Changing a live gate would change the future sampling history.

### Do broad checks help at the same expected cost?

We reran all 576 primary blocks using a second implementation with deques, recomputed sums, explicit cue handling and a different history encoding. All stored endpoint rows including check and control counts agreed. At each observed pre-action history in the second half of a block, define $D_i$ as its broad indicator. Define $r_i$ as the error probability of the narrow prediction given by the sign of W, with fair random ties, under the **actual** next-bit law. A narrow prediction loses control on half its errors because the first signal is independently fair. Thus the original one-step control and that for randomly relocating broad checks at the same expected rate within each block are

$$
C=1-\tfrac12\overline{(1-D_i)r_i},\qquad C_{\rm rnd}=1-\tfrac12(1-\bar D)\bar r.
$$

The advantage is half the empirical covariance of D and r, using divisor n. Both use a second probe at rate $(1+\bar D)/2$. The comparator keeps the sign of the very same memory. It randomizes the broad setting independently of the current situation. The calculation integrates over the next bit and both first signals. It does not train a rival on a counterfactual trajectory.

| Source | Second probe | Trace | Random allocation | Difference in points |
|---|---:|---:|---:|---:|
| I | 56.29% | 93.38% | 91.59% | +1.79 |
| II | 57.11% | 92.23% | 90.32% | +1.91 |
| III | 54.93% | 91.14% | 89.97% | +1.17 |
| Equal-weight mean | 56.11% | 92.25% | 90.63% | +1.62 |

All 192 per-start average differences were positive. The across-start standard deviation of that difference was 0.0422 percentage points. The advantage measures the timing of extra probes on the sampled histories. A tested episode always routes correctly, so a probe also has direct use on that very episode. No part of this comparison establishes that the controller values knowledge for future use.

## 6. A stricter question

An empty buffer and one with 64 observations of each bit have identical current decisions. An irreducibly random source can hold a controller in D for as long as it remains unpredictable. A newly encountered but learnable source can do the same at first. The present readout does not distinguish these reasons. More generally, replacing the polarity generator by any other mechanism with the same conditional distribution of observable replies under all permitted probes preserves the law of every transcript by induction. A successful prediction of an observation cannot by itself identify its latent cause.

A sharper assay would separate the immediate routing benefit from the future information gain. Allow one observation of either a familiar uncontrollable fair source or an initially unfamiliar persistent source with the same marginal prediction. Hold the immediate motor outcome fixed and intervene on whether future retrieval is possible. Test whether sampling tracks the value of the information after controlling for recency, novelty, visit count and action frequency. That experiment remains open.

## Scientific context and scope

* [Nassar, Wilson, Heasly and Gold (2010)](https://pmc.ncbi.nlm.nih.gov/articles/mid/NIHMS236537/) distinguish changes in latent dynamics from variation around a stable rule. Their work motivated the noise versus change question.
* [Razmi and Nassar (2022)](https://www.jneurosci.org/content/42/12/2524) study how unexpected events can drive different updates under change points and outliers. Their models and evidence are distinct from these binary circuits.
* [Naghshvar and Javidi (2013)](https://arxiv.org/abs/1211.2291) distinguish sequential sampling and adaptation in active hypothesis testing. The limited equal-budget comparisons here claim no general optimality.

This is a finite-model experiment with specific wiring and strong statistical regularities. It supplies neither an empirical result about human cognition nor evidence about consciousness or cosmology. Artem Prianishnikov posed the research direction and question. ChatGPT designed the concrete tests, implemented and ran them, and wrote the materials. No independent review or scientific priority is claimed.
