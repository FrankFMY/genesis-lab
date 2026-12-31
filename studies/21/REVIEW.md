# Genesis 21.0 · Learning which lesson will matter later

[Data and reproduction](README.md) · [Primary design](PLAN.md) · [Transfer](TRANSFER.md) · [Coactivation](SPREAD.md) · [New rules](LESSON.md)

## 1. What would count as evidence?

A scarce observation has no predictive value for an immediate test. Its content can improve a later test. We ask whether experience changes requests toward observations that make a difference on that later test. We also ask whether relations learned separately can guide the **first** request before any complete trial.

For a fixed environment and evaluation protocol, let $V(a)$ be expected later accuracy when an outside experimenter forces lesson $a$, including all downstream learning and predictions. This defines one operational meaning of value. No controller receives $V$, compares grades, or optimizes a supplied loss. The system observes examples, including inputs and outputs of machines. Those are informative data. There is no teacher signal specifying a correct lesson, no reward, penalty, differential survival or cross-run selection. The definition of success and a choice of representable worlds come from the investigator.

We distinguish three claims.

1. An agent can acquire records that let it choose a lesson with larger $V$. We give positive examples with controls.
2. It can transfer that preference through connections that have never been experienced jointly. A coactivation network does this in our restricted families.
3. It represents the temporal value of the information, the cost of forgetting or a desire to know. The same network supplies a counterexample to inferring this from the first two behaviours.

The four designs were recorded in sequence. Each later design was informed by earlier observations. The third and fourth designs make use of symmetry calculations. Neither the high scores nor subsequent design changes constitute independent confirmation.

## 2. Timing without a reward signal

Each side has a fresh fair sign $X$ each episode. The controller requests one side before seeing any current content. In the main task both current outcomes are independent fair signs. For each of four later questions on each side draw a fresh fair $Z$ and use a fixed hidden polarity $\sigma$ for that wire. The eventual answer is $Y=\sigma XZ$. On a timely wire the working context $C$ is $Z$. On a late wire $C$ is an independent coin. The true $Z$ is available in the completed archive. All later forecasts are committed without any later outcome. The delay is a logical ordering, with no simulation of waiting costs or physical time.

The timely triple $(X,C,Y)$ is uniform on four atoms, the late triple on eight. Every pair of coordinates has the same distribution in both roles. Their complete $(X,Z,Y)$ archives also have the same law up to fixed relabelling. The current slot has all eight atoms. Thus neither the present task nor a comparison of completed archives identifies timely usefulness.

For each selected side store the last $m=32$ episodes. A proposal picks a uniform side, a uniform slot among all five and two independent record indices with replacement. Accept if the stored triples match, retry otherwise. Missing slots read as fresh independent uniform triples. A separate forecast instrument uses majority at the available inputs, pooling over $X$ for the unchosen side. Ties use fair coins. No forecast updates the choice process.

With $n_{jt}$ occurrences of triple $t$ in slot $j$ in a full FIFO, the local acceptance probability is

$$
r=\frac{1}{5m^2}\sum_{j=0}^4\sum_t n_{jt}^2 .
$$

Consequently the next choice of side $i$ has probability $r_i/(r_1+r_2)$. In the population, a side with $k$ timely slots has rate $(5+k)/40$. The main population share is $9/14$. In the time trade-off, one side helps only today and the other only on $k$ later questions. The latter gets $(5+k)/(11+k)$. Equal opportunities give exactly one half. Time has no special coefficient. Counting four reuses of a bit four times is an explicit modelling choice.

### Exact finite-memory prediction

A port updated on every visit has an invariant FIFO law $\nu_i$ of independent episodes from its own distribution. Within an episode the five slots share $X$. If $T_i$ is that port's per-visit update, the joint decision-time law in an unchanging regime is proportional to

$$
\pi(s)\ \propto\ \left(\sum_i r_i(s_i)\right)\prod_i\frac{\nu_i(s_i)}{r_i(s_i)} .
$$

Indeed selecting $i$ cancels both the sum and $1/r_i$, so its update preserves its factor $\nu_i$. Summing the updated fluxes proves invariance. Fresh data are independent of selection given the side. All full-table rates are positive. Flushing the queues can reach any feasible ordered contents. Thus the finite chain on FIFO contents has a unique recurrent stationary law. Integrating a chosen side's flux gives the limiting share $H_i/\sum H_j$ where $H_i=1/\mathbb E_{\nu_i}[1/r_i]$. The same identity was used in study 20. It applies within a fixed regime, without the transient immediately after a swap.

Here is a tractable way to compute $H_i$ without assuming independent slots. Condition on the number $a$ of positive $X$ values in the $m$ episodes. Within each of the two groups of sizes $a,m-a$, a timely slot distributes records over two uniform categories and a late slot over four. The counts of within-category pairs add across groups and slots. Conditional on the full sequence of $X$ the slot statistics are independent, and their laws depend only on $a$. Let $B$ be the sum of those pair counts. Then $r=(5m+2B)/(5m^2)$.

[theory.py](theory.py) convolves the count polynomials for the groups and slots and mixes over $a$ with binomial weights. It packs nonnegative integer coefficients in base $2^{16m+1}$, exceeding the total mass for every product. For the weak control the category probabilities conditional on $X$ are $3/8,1/8,3/8,1/8$. The program checks the total mass and $\mathbb E r=r_\infty+(1-r_\infty)/m$. It rounds only for output. [certificate.py](certificate.py) separately counts the depth-two cases.

| Side pair | Limit at depth 32 | Measured late share |
|---|---:|---:|
| Four future uses vs none | 62.0754% | 62.0687% |
| One later vs one now | 50.0000% | 50.0029% |
| Four later vs one now | 58.5401% | 58.5286% |
| Useful vs predictable without the lesson | 50.0000% | 50.0461% |
| Noisy useful vs predictable without the lesson | 41.4176% | 41.4410% |

### What survived the interventions?

The five 2,048-episode blocks assigned timely access to A, B, neither, A and B. The initial side alternated across starts. We use the last 1,024 decisions in each open block. On closure the former B side received 50.13%. On the first post-swap decision 198 of 512 requested the new timely side. The [bins](results/bins.csv) are disjoint. Every start chose the timely side more than half the time in each of the four open late windows.

The archive version learns from complete future $(X,Z,Y)$ records and requests the timely side 50.02% of the time. Replaying only the current slot, preventing writes or omitting any one coordinate yields a share near one half. In the weak condition the less useful competitor has $Y=\sigma C$, so $X$ adds nothing. It wins because its records recur more often. This is a direct falsifier of general value maximization.

Denying the instrument $X$ after the request leaves the actor's inputs untouched. The paired streams gave 5,242,880 identical actions and writes. The drop from 65.51% to 50.00% later accuracy is therefore invisible to the chooser. This effect follows from the information flow. A policy cannot react to an intervention it never observes.

## 3. First use of separately learned links

There are $d=3$ channels at each display A, B, C, D and $q=4$ symbols per channel. Each adjacent map permutes channels and independently relabels symbols on each wire. Calibration shows only adjacent display pairs on independent inputs, with all $4^3$ combinations once per link in the balanced case. A complete A–D record never enters memory. Probes are frozen with no test learning. A present question has an independent uniform answer.

For this second experiment only, announce the channel $j$ to be asked about later on D. Sample a uniform address path from D to A. From a random D symbol read a random stored match at each link, then return on the same addresses with fresh draws. Accept the path on returning to the starting symbol. Empty conditional reads are uniform. For later prediction, average the forward conditional distributions over all address paths from the acquired symbol to $j$, using a random maximum. The choice algorithm receives no score.

**Balanced formula.** With $L$ transitions there are $d^L$ paths ending at the announced address and one of them preserves the symbol under the round trip. Every other path has a uniform transition somewhere. A uniformly relabelled symbol stays uniform. Thus the return probabilities are 1 and $1/q$. There are $d^{L-1}$ paths from each lesson. The exact chance of selecting the relevant source is

$$
p=\frac{d^{L-1}+q-1}{d^L+q-1}.
$$

That source permits perfect forecasting by the path mixture since all the other terms are flat. The others give accuracy $1/q$. Here $p=2/5$ and expected future accuracy is $11/20$. A physical derangement of the final map with stale calibration gives a new relevant source of weight $d^{L-1}/(d^L+q-1)=3/10$. Replacing only the C–D examples restores $2/5$. The balanced baseline had 199 first hits in 512 worlds and 40.035% across all frozen probes. On the changed map the first-hit count was 181, with 39.865% across all probes. Do not treat 192 probes of one memory as 192 independently trained worlds.

In [transfer.cpp](transfer.cpp) the memorized empirical transition probabilities give a second calculation per path. Multiply its three reverse matrices by its three forward matrices and divide the trace by $q$. That is the probability of return from a uniform symbol. The measured samples use literal record draws. The return preference and path alignment are supplied here. The next design removes both.

## 4. A network without a return test

The 51 cells represent the 48 channel-symbol pairs and three environmental cues. Start with $W=0$. For every glimpse with activity $v$, add $v_i v_j$ to every distinct pair of cells $i,j$ symmetrically. Within-display pairs are included. Training consists of the adjacent examples and separate cue glimpses. Each cue co-occurs $n$ times with a fresh uniform symbol at its associated D channel. The cue-to-channel permutation is hidden. These symbols are unrelated to later test values.

Before any lesson value is available, inject only the cue. Propagate by multiplying by $W$ four times and request the channel of the largest of the twelve A responses, breaking ties uniformly. Four is the shortest possible distance from the cue to A. Only adjacent cross-display blocks can contribute at that step. No explicit path is selected. The actuator grouping, first-arrival time and competition between cells are designed. The later instrument starts from the acquired A symbol, propagates three steps and reads the largest response among the four cells of the actual question channel.

### Balanced transmission lemma

With complete calibration a block of counts for a related pair of channels is $bP$ for a permutation matrix $P$ and $b=q^{d-1}$. An unrelated pair gives $bJ$, where $J$ has every entry $1/q$. In a product, any $J$ makes the whole path uniform because $PJ=JP=J^2=J$ for permutation matrices. Let $h$ be the vector of cue symbol counts with sum $n$. Between a given source and target there are $M=d^{L-1}$ channel paths. Dividing by $b^L$, the A response of each irrelevant channel is the constant vector with entries $Mn/q$. The relevant channel has response

$$
\frac{Mn}{q}\mathbf 1+P_* \left(h-\frac{n}{q}\mathbf 1\right)
$$

for the composed relabelling $P_*$. This follows by adding one permutation path and $M-1$ flat paths. Even within-display and within-layer associations cannot change these first arrivals. The formula requires full balanced link exposure and exact linear propagation.

If $h$ is nonconstant, the **largest and smallest** cells both lie in the relevant channel. The sum of responses is the same at every channel, so proportional sampling has chance $1/d$. If $h$ is flat, all cells tie. The flat probability under independent uniform cue symbols is zero unless $q$ divides $n$. When divisible it is

$$
F_n=\frac{n!}{((n/q)!)^q\,q^n}.
$$

Hence the maximum and minimum rules select the relevant source with probability $1-(1-1/d)F_n$. For $n=q=4$, $F_n=24/256$, the request probability is $15/16$ and expected prediction accuracy is $61/64$. Under an unseen remote derangement the relevant-source probability is $F_n/d=1/32$. These are distributional predictions. In our fixed data 136 of 1,536 cue histograms were flat. The average conditional probability was 94.0972% and the realized proportion 94.4010%. The first request alone succeeded in 484 of 512 worlds. Uniform exposure of every cue symbol forces a tie even though the correct D channel is still evident from the training records. Repeating each of those four cue examples either once or twice with equal probability makes the flat probability $2/16$, giving a predicted share of $11/12$ for cue jitter alone.

### Why exact sensitivity is fragile

Give the highest response a required relative excess $\epsilon$ above the common background. Otherwise take a uniform action. Failure to clear the threshold is exactly the event

$$
\max h_i \le \left\lfloor (1+\epsilon M)n/q \right\rfloor .
$$

[The table](results/sensitivity.csv) counts strings under this occupancy cap by adding one symbol at a time and summing over positions for that symbol. When $\epsilon=0$ the ideal share tends to one as $n$ grows because the flat probability tends to zero (already the probability of one bin equalling $n/q$ tends to zero). For every fixed $\epsilon>0$ the share tends to $1/d$ by the law of large numbers. With $n=64$ and three transitions the two predictions for zero and 5% thresholds are 99.87% and 38.15%. This is a post-hoc theoretical stress test.

**Time invariance.** The coactivation matrix is a sum of symmetric pair increments. Reorder any training glimpses, or interchange which member of a simultaneous pair is called earlier. The final matrix is identical. With identical cue and random tie stream the selected lesson is unchanged. The trial imposes a temporal order on choices and tests, yet the winning rule can operate entirely through atemporal association. Relabelling which downstream use matters without providing evidence cannot be detected. If any of $d$ independent equiprobable future goals can follow identical histories, every policy has average chance $1/d$ of picking the unique relevant lesson under that intervention.

## 5. A new law learned from the requested examples

The final trial adds 24 cells representing six attributes with four levels each. In each trial each of the three A machines has its own new hidden coordinate $a$ and independent permutation $f$. An object $x$ produces machine output $f(x_a)$. A lesson shows 64 pairs of objects and **one chosen machine's** output. The choice already happened before these examples were seen. No held-out target is observed during learning. The agent retains the earlier links and adds the coactivations from the lesson. Between probes the earlier memory is restored.

For a new object stimulate its six attribute cells. The first possible arrival at D takes four steps, the first through the chosen A machine and the next three through the old links. [objects.cpp](objects.cpp) factors that matrix product for efficiency and checks it against full propagation on basis vectors in the first two worlds per condition. Success uses the conditional probability of a correct prediction under uniform tie breaking, evaluated over all 4,032 held-out objects.

**Perfect transfer in a limited class.** For the balanced design, enumerate $x,y,z$ over four symbols, and use columns $x,y,z,x+y,y+z,z+x$ modulo four. Randomly reorder columns and independently permute their values. Before relabelling, fixing two columns leaves exactly four triples. This follows by choosing the shared coordinate freely for two sums, solving for the remaining variable in a sum containing one already fixed coordinate, or choosing a free coordinate in all other cases. Thus each pair of column values occurs four times. Each single value occurs 16 times. Distinct tuples stay distinct after relabelling.

The informative feature gives 16 votes for one response. Each of five others gives four votes to every response. The A vector therefore has one entry 36 and three entries 20. With the correct lesson, the balanced links transmit this contrast to the correct D channel. With any other lesson all paths are flat. Hence every request with hit probability $p$ has expected later accuracy $1/4+3p/4$. The balanced experiment gave 95.8008% against 49.5117% under a fair schedule. Even the ideal conditional forecast is one of only 144 possible single-feature laws per machine. The 4,032 examples measure exhaustive recombination, not 4,032 independent facts or open-ended generalization.

**Failure under interactions.** Replace the law by $f((x_a+x_b)\bmod 4)$ for two different features. The request process is identical, yet the measured score was 24.67%. A strict additive readout cannot implement the whole class. Hold other coordinates fixed and let each of these two take 0 or 2. The difference between scores for labels $f(0)$ and $f(2)$ would have to be positive on both diagonal corners and negative on both off-diagonal corners. An additive difference has equal sums on the two diagonals, a contradiction. This argument concerns the full input domain and exact prediction, without asserting a 25% upper bound. The measured fraction is specific to this experiment.

### Ordinary random samples (additional exploratory analysis)

Use 64 independent input triples with replacement at each adjacent link and a random 64-element subset of the 4,096 objects for the lesson. The raw network achieved 27.59% against 27.80% with the same representation and a fair lesson schedule. The paired difference was −0.21 percentage points (approximate 95% Monte Carlo interval −0.69 to +0.28). There was no clear gain in delayed accuracy here.

We then use a **supplied** contrast code $4e_s-\mathbf 1$ for each observed four-symbol group in training, retaining the single active context and testing with one stimulus per present group. This subtracts the uniform reference level, not the exact empirical frequency. It changes both acquisition and prediction. A pair of active codes contributes an outer product to the cross-block weights. Signed contributions do not carry performance signals. With this encoding the selected lesson was relevant 93.68% of the time. Later accuracy reached 93.42% against **48.80% with exactly the same encoding and fair choice**. The paired gain was 44.62 points (42.68 to 46.56) and was positive in 481 of 512 worlds. Comparing 93.42% with 27.59% would mix the choice effect with a change in learnability. The design and representation were chosen by the investigators. Validation on independent families of tasks remains open.

## 6. Reliability, background and limits

A run or world is the unit of analysis. For a proportion or paired difference we average the 512 world-level results and use $1.96$ times the sample standard deviation divided by $\sqrt{512}$ as a descriptive Monte Carlo half-width. These ranges quantify simulation variation under the specified model. They do not address design selection or the many exploratory comparisons. All streams are seeded pseudorandom numbers. The 192 probes per world in the path task, three contexts per network and 4,032 related test tuples per lesson remain clustered.

The [independent Python implementation](audit.py) regenerates the first controller's entire example history. It also recomputes ordinary random lesson scores via transposed empirical operators, starting from the possible answers rather than constructing the full undirected matrix. For both encodings and all 512 worlds it checked the request counts, present totals and the sums of conditional accuracy over held-out examples. This is internal software verification. No external laboratory replication or peer review is claimed.

* [Bialek, Nemenman and Tishby (2001)](https://pubmed.ncbi.nlm.nih.gov/11674845/) study shared information between past and future. Accessible predictive information and a motive to obtain it are different questions.
* [Bickford Smith et al. (2023)](https://proceedings.mlr.press/v206/bickfordsmith23a.html) explicitly use predictive relevance for acquisition. Our methods do not evaluate that information criterion.
* [Wang, Schoenbaum and Kahnt (2020)](https://pubmed.ncbi.nlm.nih.gov/31961854/) study inference from separately acquired cue associations in a sensory preconditioning task. Their value-conditioning phase and biological claims are outside the present experiment.
* The [PDP pattern associator chapter](https://web.stanford.edu/group/pdplab/pdphandbookV3/handbookch5.html) describes local product updates, linear activation and centering. Those ingredients are established methods. No priority claim is made for them or the present analysis.

**Next test.** Separately teach that one storage route will lose its contents before use. Announce the route's availability through a new cue without altering the topic relationships. Test the first fresh request when a reliable but less predictive alternative exists. Hold the certainty of the eventual question and the sensory frequency of both lessons fixed. A system driven entirely by the present topic association should continue to request the doomed lesson.
