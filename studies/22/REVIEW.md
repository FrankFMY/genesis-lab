# Genesis 22 · What can internal rehearsal preserve?

[Reproduction guide](README.md) · [Data](results/) · [Certificate](certificate.py) · [Russian report](Genesis-22-Report.pdf)

## 1. The claim and the missing claim

In [study 21](../21/REVIEW.md) a controller requested a useful lesson even if we silently prevented its use. Here a controller sometimes has an intact rule **now**, but will lose it before a question. Does it learn to spend its one action keeping that rule available? Holding the eventual loss fixed makes the order of events identifiable. A useful intervention must precede the loss. Asking a teacher after forgetting is a different action.

We require three observations. The choice should move with a hidden change in memory risk. It should depend on which topic will be needed. Preventing the selected write at the same decisions should impair later use of the old knowledge. In the strongest variant we remove the future answer from the choice circuit altogether. All three checks pass in a deliberately narrow task family. No controller receives a reward, punishment, correctness bit, external scalar loss or reproductive advantage. No starts are selected for publication.

The experimenter supplies a long-lived action memory, a limited lesson memory, a question distribution, an action for rehearsal, an exploration rule and a preference for a form of statistical regularity. Inputs include demonstrations of tasks. The agent learns **which command to use under which cue**. It does not construct its learning rule or select what counts as success. Reinforcement from an externally supplied payoff is absent. A built-in tendency to prefer predictable signals is a substantial prior. An account in terms of an acquired habit is sufficient. There is no test here of a subjective desire to know, a representation of personal identity or a universal law of agency.

## 2. A one-record experiment

Every episode has three unrelated uniform four-valued records. P is currently readable. N can be studied once. R was evicted and can be retrieved from an external archive. One unlabelled button copies one of the three into the only protected register. Motor identities and display alphabets are fixed random permutations within a start. The action precedes the question and possible loss. The old ordinary record is deleted either before use or immediately afterward. All other accesses have the same timing. A failed read gives an independent uniform output.

An external reader scores a fixed interpretation of the read. Let $p_j$ be the demand probability of topic $j$, $h$ the risk of early erasure of P, and $r_{aj}$ the probability of a good trace given action $a$ and topic $j$. For an alphabet of size $q$,

$$
V(a)=1/q+(1-1/q)\sum_j p_j r_{aj}.
$$

With no intervention $r=(1-h,0,0)$. The respective gains in units of $1-1/q$ are $p_P h,p_N,p_R$. Demand is usually $(4,2,1)/7$. P becomes preferable to N at risk greater than one half. This calculation is external.

### Coincidence controller

The first controller sees a cue, chooses a motor and later stores the triple of question topic, read and subsequent world symbol $(J,Z,Y)$ for that cue and motor. The two symbol alphabets are independently permuted per topic. It proposes a random motor and accepts when two independent bank reads agree, repeating until accepted. Empty positions give fresh random triples. With $k$ filled positions, counts $c_t$, capacity $m=64$ and $B=48$ possible triples, the match probability is

$$
r=\frac{\sum_t c_t^2}{m^2}+\frac{1-(k/m)^2}{B}.
$$

The integer sampler uses weights $B m^2 r$. A separate literal rejection run gave 49.51% versus 31.20% selection of P. The main run gave 49.53% versus 31.15%. With the loss moved past the question for both cues these shares approached 31% for both. With choices based on post-erasure reads alone both rose to about 49.5%. Removing either symbol coordinate or making the copy button ineffective eliminated the timing preference. A downstream intervention preserved all 8,388,608 choices and all records exactly while reducing early-loss accuracy from 54.57% to 24.89%. This is a distinction between the internal sensor and the separate evaluation reader.

For a fixed arm with a population of independent observations, a reliable read gives a uniform matched pair up to recoding and an unreliable read gives a uniform independent pair. The probability of a triple collision is

$$
C_a=\sum_j p_j^2[1+(q-1)r_{aj}^2]/q^2 .
$$

Indeed each conditional pair law is $U+r_{aj}(M-U)$ where $U$ is uniform over all pairs and $M$ uniform on a bijection. The cross term vanishes. Comparing P and N gives $p_P^2(2h-h^2)>p_N^2$, hence a population crossover at $1-\sqrt{1-(p_N/p_P)^2}$ for $p_N\le p_P$. Here it is about 0.134. At risk 0.25 P was chosen 37.29% and N 33.65%, even though N gives the larger gain. The formula describes a population comparison. Finite adaptive banks have residence-time bias and transient effects. A jammed output also attracts P since a constant times a uniform variable has the same collision probability as a bijection.

## 3. Combining separate records before any joint practice

[Transfer design](TRANSFER.md). In isolated practice, the agent observes a memory context, motor, topic, read and later event. Separately it encounters agenda cues and subsequent topics without motors. The first joint probe combines them. No probe updates the system. Nine risks from 0 to 1 in eighths and all six permutations of the agenda give 54 combinations per start. Each motor, topic and context cell has equally many examples. Each agenda has the indicated sample depth in its own stream. We average ties exactly. A fully specified table uses all equally weighted realizations.

For the conditional pair law $M_{aj}$, a motor-specific code adds 2 to its own component and subtracts 1 from each other component. Summing positive components with topic weights gives a score proportional to

$$
D_a=\sum_j p_j\sum_{z,y}[3M_{aj}(z,y)-\sum_b M_{bj}(z,y)]_+ .
$$

When one motor changes topic $j$ by $\Delta_j$ and both others have the same baseline, the three contributions before weighting are $2c|\Delta_j|,c|\Delta_j|,c|\Delta_j|$ in appropriate order, $c=1-1/q$. This follows from the equal positive and negative masses of $M-U$. With one distinct motor per topic, $D_a=c(\sum_j p_j|\Delta_j|+p_a|\Delta_a|)$. For nonnegative changes the ranking agrees with the reader's gains. This equality depends on the specified symmetry.

| Examples | Best-action share | Fraction of attainable gain | Expected accuracy |
|---:|---:|---:|---:|
| 16 | 67.83% | 82.48% | 68.59% |
| 64 | 92.02% | 97.33% | 74.19% |
| 256 | 98.55% | 99.71% | 75.08% |
| 1,024 | 99.86% | 99.98% | 75.19% |
| Complete | 100% | 100% | 75.20% |

Gain is measured from doing nothing, summed across the 54 cases before division. Being offered the complete tables tests the algebra under recodings. The finite samples test estimation. Destructive commands expose a defect in the use of absolute values.

## 4. Direction and the meaning of an answer

[Direction design](DIRECTION.md). I scores the total variation between a joint law and the product of its marginals. A compares the motor contrast with a supplied set of paired sensor addresses. F chooses uniformly. With equal sample sizes the factor used in the code for I is common. For A the reference contribution is three times the activation on paired addresses minus a common term. Under a correct reference this is an implicit grading device. Under a wrong reference it can be actively misleading.

$$
I_a = \sum_j p_j \sum_{z,y} [M_{aj}(z,y)-M^Z_{aj}(z)M^Y_{aj}(y)]_+ .
$$

On ordinary channels $I_a=c\sum_j p_j r_{aj}=V(a)-1/q$. A constant read and an erased trace both have zero dependence. A consistently shifted output remains maximally dependent while being wrong under the fixed reader. This preserves information under a different mapping. Calling it total information loss would misdescribe the intervention.

| Complete frequency tables | D | I | A | Highest achievable |
|---|---:|---:|---:|---:|
| Early loss | 67.86% | 67.86% | 67.86% | 67.86% |
| P command destroys safe record | 25.00% | 89.29% | 89.29% | 89.29% |
| Constant P output | 25.00% | 46.43% | 46.43% | 46.43% |
| Systematic shift on P | 10.71% | 10.71% | 46.43% | 46.43% |
| Wrong reference only | 67.86% | 67.86% | 46.43% | 67.86% |

Accuracy uses the fixed reader and the action selected by each circuit. [Finite data](results/direction.csv) include 64 and 256 observations per cell. In stage 4, we switch to the empirical I readout with unequal bank sizes, normalized within each motor.

## 5. Rehearsal of a previously learned rule

[Fourth design](REHEARSAL.md). Independent tasks are fresh each episode. An object has six four-valued features and a rule returns $f(x_i)$, a permutation of one hidden feature. A lesson consists of all 64 choices of $x,y,z$ in the following row, with the three offsets fixed and sums reduced modulo four.

$$
(x,y,z,x+y+a,y+z+b,x+z+c)
$$

Group number is $a+4b+16c$. Different groups are disjoint, and any pair of columns is uniform. For two sum columns, fix the shared variable and solve for each remaining one. Each lesson is compressed to counts of feature, value and output. For a query sum the six rows indexed by the object's values. The governing feature contributes 16 votes for the correct answer, and five unrelated features contribute four votes per symbol each. Hence the scores are 36 versus 20 for **every** object. This explains why a clean student can teach the next one.

Three ordinary FIFO blocks hold associative counts. After inserting R, filler, P, filler, only filler, P, filler remain. All initial lessons use group 0. Spend one command on a group 1 lesson. P predicts 64 new objects from its own votes without access to the true rule. N obtains new demonstrations. R can be relearned from an external source. The intervention leaves P, filler, selected. One interference block expels the original P either before or after a query on groups 2 through 63. We read the newest available matching block. A repeated rule is held in ordinary capacity. The policy's own history persists separately across episodes and never enters content retrieval.

A test conditional on P being chosen gives 571,392 successful out-of-sample predictions ($144\times3968$) after eviction. In a clone where the P write is replaced by filler, exactly one of four possible guesses succeeds per case. Conditional capability, autonomous choice and realized accuracy have different denominators.

For each cue and motor the controller retains the last 64 triples. If a motor has $n$ records with topic counts $n_j$ and pair counts $c_{jzy}$, its score is

$$
\widehat I = \sum_{j:n_j>0}\frac{\sum_{z,y}[n_j c_{jzy}-c_{jz+}c_{j+y}]_+}{n n_j}.
$$

Empty scores are zero. With probability 1/4 use a uniform command, otherwise maximize this score with uniform ties. The ceiling for one command is 5/6 in expectation. Topic weights are estimated separately in each bank, which introduces sampling variation. No risk bit or task label is supplied to the choice circuit. It sees just the cue at decision time and later the encoded triple for the chosen command. Each start sees three blocks of 1,024 cue pairs, switching the risk assignment and then returning to its original mapping without a reset. We use the final 512 pairs of each block. This is a large amount of practice.

With the future event visible after action, P was selected 83.25% under early loss versus 10.13% under late loss. Reversing demand between N and R raised safe R selection from 12.47% to 77.37%. Removing uniform exploration reduced the P contrast to about one percentage point. A circuit can lock onto its first positive evidence. With access only to the post-erasure state it repeatedly rehearsed even the safe record.

## 6. The outcome-blind test

[Additional design](ECHO.md). The input after the choice is now the topic and two **internal** answers. No subsequent world symbol enters the controller. An outside experimenter scores the first answer. A generic probe changes one uniformly random coordinate by an independently chosen nonzero shift. The axis and shift are kept fixed while drawing a starting object from groups 2–63 until its neighbour is in those groups too. The acceptance event depends only on group, axis and shift. The three base coordinates remain uniform. Hence so does the governing coordinate. Two independent output alphabets are fixed at random per topic.

Changing one of the five irrelevant features preserves the answer. Changing the governing feature makes it uniformly one of the three different symbols. A clean pair before recoding has probability $5/24$ at each equal pair and $1/72$ at each unequal pair. Its distance from independent uniform draws is $5/6-1/4=7/12$. The relation persists under separate fixed symbol permutations. An unavailable trace produces two independent guesses. The engineered pair sampler and this difference in error structure supply the evidence. The system learns to act on it.

| Observations or intervention | P before early loss | P before late loss | Early accuracy, all topics |
|---|---:|---:|---:|
| Two internal answers | 81.86% | 13.72% | 63.06% |
| Uniform commands | 33.30% | 33.36% | 49.98% |
| Simple coincidence | 44.67% | 31.66% | 53.25% |
| Two independent objects | 33.04% | 32.78% | 49.92% |
| P write always missing | 12.24% | 12.76% | 41.74% |
| Coherent shift of P | 81.86% | 13.72% | 16.32% |
| Constant P read | 8.33% | 8.30% | 42.42% |
| Coherent invented rule for gaps | 32.96% | 33.86% | 49.85% |
| No future P questions | 8.34% | 8.31% | 62.31% |

In each timing condition the main estimate uses 786,432 decisions in late windows. All 512 starts had a positive P contrast in all three windows. The mean paired difference was 68.14 percentage points with a descriptive 95% Monte Carlo interval [67.65, 68.63]. At the first appearance of the newly threatened cue immediately after the swap, only 55 of 512 requested P. In its last window the share was 81.97%. This is adaptation over repeated episodes. It is not foreknowledge of a hidden switch.

On 449,053 early queries about P, there were 387,777 correct answers (86.35%). Substituting filler for the P write at the same decisions gave 111,937 (24.93%). The experiment uses the same fallback draw. This direct intervention holds the whole trajectory fixed and therefore does not estimate long-run adaptation to broken writing. In the separate missing-write run the agent experienced that failure and redirected its requests. For all topics the gain over matched fair commands is 13.07 points [12.95, 13.20]. The effect of disabling writing while freezing decisions is 35.07 points [34.93, 35.22] across all topics.

### Two limits of this observation channel

**Fabricated memories.** Replace every gap with an independent fresh rule of the same family, held fixed over the two responses. Its pair law is exactly the same as a real rule's, conditional on the topic. Consequently, conditional even on any prior permitted history and next action, the observations have the same law regardless of which motor preserves a trace or which cue predicts its loss. Induction gives identical history laws for any policy with those inputs. With random motor names a controller cannot identify the preservation button better than chance from such records. This is an identification failure of the channel. The simulated contrast interval [−2.22, 0.43] points is consistent with it.

**Coherent error.** Keep the usual independent gaps, but compare a working P rehearsal with one that shifts every student answer by one modulo four. The paired-output law is invariant under simultaneous permutation of the two answers. A policy seeing just the permitted records has the same history law in these worlds. For our particular dependence controller and shared random inputs, even the realized commands coincide. The shifted entries constitute a fixed permutation within a cue, motor and topic table. The I score is unchanged at every step. Accuracy on P falls to 4.50% under early loss. The hidden relation still exists in the wrong convention.

### Sharp cost of having no reference

Give the decision maker the motor meanings and certainty of early loss. Only the identity versus shifted student remains unknown. With a fixed downstream decoder and demand $(4,2,1)/7$, action accuracies in P,N,R order are $(19,13,10)/28$ and $(3,13,10)/28$. No number of past internal pairs can distinguish the worlds. R is dominated by N. If the probability of P is $s$, regret is at least $6(1-s)/28$ in the first world and $10s/28$ in the second. The minimum over $s$ of their maximum is

$$
s^*=3/8,\qquad \mathcal R^*=15/112\ \text{ (about 13.39 percentage points)}.
$$

Randomizing between P and N at these probabilities attains the bound. A prior of 5/8 on the first world supplies a matching lower bound. This claim concerns a known high-risk decision, the two specified alternatives and fixed answer decoding. A detector comparing the parity of the old and new internal predictions for the same object before eviction would separate identity from a +1 shift with one bit. It would miss +2. This observation is outside the tested channel. A reference can be informative without being an external reward.

## 7. Durability, corruption and recovery

[Repeated rehearsal](REHEARSAL.md) and [follow-up](REPAIR.md). Conditional on rehearsal, an original group-0 lesson teaches the next batch from its own votes. Only that new block survives each generation. The 3,968 teaching objects in groups 1 through 62 occur once each. Compare the original grouping and an independent uniform shuffle, partitioned into 62 consecutive lessons of 64. Group 63 is reserved as a fixed 64-object test set. At each step we also test replacing exactly $e$ distinct generated labels by uniformly chosen different ones. Corruption positions and offsets are coupled across methods. Ties use the first symbol or first rule in lexicographic order.

| Grouping and number of corruptions per generation | Raw votes | Centered | Best feature | Best feature and permutation |
|---|---:|---:|---:|---:|
| Balanced, 0 | 100% | 100% | 100% | 100% |
| Shuffled, 0 | 25% | 99.19% | 100% | 100% |
| Balanced, 16 | 25% | 36.45% | 99.71% | 100% |
| Shuffled, 16 | 25% | 25.18% | 96.92% | 100% |
| Shuffled, 32 | 25.00% | 25.03% | 24.80% | 71.44% |

Entries are generation-62 accuracy across 512 starts. Without injected noise the raw shuffled votes fell from 83.44% at the first replacement to 25% by generation ten, when all 512 were constant on the reserved set. A constant response on these probes does not imply it is constant everywhere. Centering subtracts $6n_k/4$ from each score, where $n_k$ is the number of labels of class $k$ in that lesson. Its 99.19% mean on clean shuffled data includes **322 of 512** perfect final test sets. The next solver chooses the feature whose four rows have the largest sum of modal counts. The strongest additionally constrains the mapping to a permutation. Both are given structural information.

**Raw-vote guarantee.** The clean margin is 16. One changed label reduces it by at most 12, twice the six matching features. Thus every prediction remains correct in every generation with at most one arbitrary corruption per balanced batch. This bound is sharp. For group 0, target the first feature with identity coding. On object 000001, changing the labels of 000000 and 001011 from 0 to 1 subtracts 5+4 from the correct score and adds the same to the competitor. The scores change from (36,20,20,20) to (27,29,20,20). This is a strict mistake on a new object. It need not cause permanent loss.

**Structured guarantee.** Among rules in the specified class, two different permutations of the same coordinate disagree on at least 32 examples in a balanced lesson. Rules on different coordinates disagree on 48. Maximizing agreement therefore recovers the original from any 15 errors in 64, at every generation by induction. At 16 there exists an ambiguous table. Take the identity and the transposition of 0 and 1 on one feature. Assign both levels to 1, leaving all other labels unchanged. Both possible originals are at distance 16. Excellent average performance with 16 random flips does not extend the worst-case guarantee. For a balanced alphabet of size $q$ and at least two features with $n$ examples, replace 32 by $\min(2n/q,n(1-1/q))$ and require strictly fewer than half that many errors.

## 8. Four answers are enough, and necessary

Retrospective mathematical extension. An observer may request answers from its own still-readable old rule on arbitrary chosen inputs, then lose the old rule. Only the answers and the shared deterministic probe design may carry information about the unknown rule. The new reader knows the family. It must reproduce the function exactly on the whole domain. Without this interface restriction one could copy parameters directly.

**Proposition.** Suppose $d\ge1$ coordinates take values in an alphabet of size $q\ge2$ and the rule is an unknown permutation applied to one unknown coordinate. With noiseless responses the smallest worst-case number of queries is

$$
m_*=\min\{m:S(m,q-1)+S(m,q)\ge d\},
$$

where $S(m,k)$ counts partitions of $m$ positions into $k$ nonempty unlabelled blocks. The same minimum holds for fixed and adaptive queries.

**Lower bound.** Pad any shorter successful paths to length $m$. If a response transcript has fewer than $q-1$ distinct symbols, at least two output labels never occur. Swapping them gives another permitted rule with the same responses, inducing exactly the same questions by induction. Every successful transcript must therefore have $q-1$ or $q$ distinct symbols. There are exactly $q!$ ways to label the blocks of a partition in either case. Distinguishing $d q!$ functions requires at least that many transcripts. Dividing by $q!$ proves the bound, even for adaptive choice. A zero-error randomized algorithm with the same bounded worst-case length can be fixed on a common successful seed for the finite rule set.

**Construction.** Assign a different such partition to each coordinate. Fill each column with a different alphabet value for each block. Ask the $m$ rows. Equality of responses reveals the partition, hence the coordinate. The distinct observed symbols fix the permutation, with at most one missing entry determined by elimination.

For six four-valued features the capacities at three, four and five questions are 1, 7 and 35. Four suffice. One design uses 000111, 011002, 102020, 220200. Each column has a different repeated pair of positions. For example, answers 0,1,1,2 identify the fourth feature, since only that column repeats at B and C.

| Question | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| A | 0 | 0 | 0 | 1 | 1 | 1 |
| B | 0 | 1 | 1 | 0 | 0 | 2 |
| C | 1 | 0 | 2 | 0 | 2 | 0 |
| D | 2 | 2 | 0 | 2 | 0 | 0 |

[Direct check](short.py) uses four outputs of the learned **old votes**. The reader receives only these answers. All 144 rules recover all 4,028 objects outside the original lesson and four probes, totaling 580,032 correct predictions. Of 1,728 possible single-answer changes, 864 silently identify a different rule and 864 are detected. This is a solution for a known class with a trusted copying operation. The controller did not invent the four questions. The 64-example and four-answer experiments have different decoders and separate test sets.

## 9. Scope and prior work

The 512 starts in each simulated regime are unselected. Repeated trials and 54 frozen probes within starts are dependent. Reported 95% intervals are mean plus or minus 1.96 times the standard error across starts, using paired differences where specified. These are Monte Carlo precision summaries within the simulation. They have no adjustment for multiple comparisons, adaptive design or model uncertainty. Six sequential notes were written before the corresponding runs. The regret bound, minimal-query result and some algebra were developed after looking at the results. Rebuilds and alternative implementations are internal checks.

The motivating connection to the earlier series is epistemic. A controller can protect a useful regularity without access to the world's correct future answer. The same controller can be unable to tell a consistent fiction from a real memory. To investigate a stronger claim we would separate a stable trace from an attractive one by varying the reliability of independently acquired evidence, and test whether the agent can acquire a comparison procedure. The present design supplies it.

Related work helps locate the questions. We do not claim priority.

* [Anderson and Schooler, 1991](https://doi.org/10.1111/j.1467-9280.1991.tb00174.x) connect patterns of need and memory with the structure of the environment.
* [Robins, 1995](https://doi.org/10.1080/09540099550039318) studies rehearsal and pseudorehearsal. Our student receives self-produced labels on supplied inputs.
* [Shin et al., 2017](https://proceedings.neurips.cc/paper/2017/hash/0efbe98067c6c73dba1250d2beaa81f9-Abstract.html) use a learned generator and solver for replay. Here there is no learned generator.
* [Mattar and Daw, 2018](https://www.nature.com/articles/s41593-018-0232-z) model prioritization of memory access in planning. Their account involves expected utility. Our agents receive no such utility.
* [Angluin, 1988](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf) provides a broader framework for exact learning with queries. Section 8 is a short counting argument for this particular multi-valued family.
