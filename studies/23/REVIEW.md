# Can another voice correct a unanimous memory?

**Genesis Lab 23.0 · Technical note · 1 January 2027**
[Run or audit](README.md) · [Measured rates](results/summary.csv) · [Monte Carlo precision](results/intervals.csv) · [Exact checks](certificate.py)

A system can learn a useful habit of asking for a second opinion even if its own records never disagree. In our strongest positive example that habit increased old-answer accuracy by 10.32 percentage points. A separate, privately generated sign could drive exactly the same observations and reverse the gain. This is a distinction between the origin of a report and the regularity of its consequences.

## What is supplied

Each episode has a new fair binary target $S$. An independent witness W measures it with fresh errors independent of the memory errors **conditional on the target and regime**. This does not imply marginal independence. A derivative E can transmit local records. The precise derivative changes across experiments. In IV and V it has privileged access to the target on concordant cases, by design. N opens another question about a fresh bit $T$. Letters W, E and N identify physical ports for the evaluator. The learner sees randomly assigned commands and locally recoded symbols. In adversarial worlds the original port names stay fixed even when their functions change.

The controllers start empty. They receive no reward, penalty, correctness bit, hidden target, trusted-source flag, fitness ranking or parameter updates from an external score. Every start survives. Each design supplies storage, a response to frequencies and an action set. In particular a hardwired preference for empirical dependence is a substantial *inductive bias*. If an internal preference itself counts as a reward, these are not preference-free mechanisms. Experiments I and VI supply a sensory prediction task. The next observation is informative. None of the designs evolves the circuitry, discovers the set of allowable interventions or learns an abstract definition of evidence.

These are six experiments with different circuits. The sequence was adaptive. [Design records](README.md#sequence) precede their respective simulation runs. The sharp envelope and two-world game in VI were developed after looking at the results. There is no independent registration or external replication.

## VI · A test without internal disagreement

[Design](CONSENSUS.md) · [Program](consensus.cpp) · [Counters](results/consensus.csv) · [Time course](results/consensus_bins.csv)

Think of three agreeing entries copied from B. The code represents their single bit of information exactly once. There is no count of votes. Two arbitrary context labels alternate within a pair. In the weak-memory context $p=P(B=S)=3/4$ and each fresh W measurement has accuracy $r=7/8$. The other context exchanges these accuracies. Roles of context labels are counterbalanced by start, interchanged after 8,192 pairs, then restored after another 8,192. Button assignments and memory persist. The contexts are observable, their meanings are hidden.

Choose one port before its first report X. For W, X and a later Z are independent given S. For E they are independent given B, each matching B with probability 11/16. For N they are independent given T with accuracy 3/4. The two old ports have exactly the same agreement with memory in either context since

$$P(X=B)=pr+(1-p)(1-r)=11/16.$$

For every (context, B, button) retain the last 256 encoded pairs. With probability 1/4 choose a uniform button. Otherwise choose a uniform maximizer of the total variation distance of the empirical joint distribution from the product of its marginals. With a binary table of counts, the score is

$$D=2|n_{00}n_{11}-n_{01}n_{10}|/n^2,$$

with empty score zero. At each visit, after X, use the most frequent prior Z at this X in the corresponding bank, breaking ties fairly. Decode that prediction as the requested answer **before** Z arrives. Then append the pair. Old requests leave T to a fair guess. N leaves B on the old output. Routing and decoding are supplied. Predicting a later observation can therefore change an old answer without an externally supplied majority vote.

### Why it works

Use signs in $\{-1,+1\}$. For a binary pair, D is half the absolute covariance. Given B, W has $E[XZ]=(2r-1)^2$ and $E[X]=E[Z]=B(2p-1)(2r-1)$. Therefore

$$D_W=\tfrac12[1-(2p-1)^2](2r-1)^2,\quad D_E=0,\quad D_N=1/8.$$

The W values are 27/128 and 7/128. Only the first beats N. With independently reliable sensors the population majority for Z given B,X follows the sign of the posterior mean of S, since $2r-1>0$. On disagreement the relative posterior masses for X and B are $(1-p)r$ and $p(1-r)$. Thus the forecast sides with X iff $r>p$ (ties at equality). For E the best forecast is B. Finite banks retain sampling error. Exploration puts a ceiling of 5/6 on the probability of a unique favourite.

| Late decisions, 6,291,456 per row | W | E | N | Old before | Old after | New after |
|---|---:|---:|---:|---:|---:|---:|
| Weak | 82.522% | 8.336% | 9.142% | 74.992% | 85.311% | 52.261% |
| Strong | 11.277% | 8.437% | 80.286% | 87.485% | 87.438% | 69.998% |
| Weak, uniform | 33.340% | 33.345% | 33.315% | 74.992% | 79.159% | 58.300% |
| Weak, synthetic | 82.522% | 8.336% | 9.142% | 75.019% | 62.151% | 52.261% |

At the first decision of the weak context W got 32.23%. Immediately after the secret reversal it got just 11.52% in the newly weak context and 81.05% in the newly strong one. By the second stage's last half those shares were 82.59% and 11.03%. The learned split took time to reverse. Removing the context leaves 55.27% versus 55.33%.

In weak memory the system fixed 1,132,938 errors and introduced 483,685. Among the 1,786,489 consultations contradicting B it adopted 1,616,623. In strong memory it adopted only 7,432 of 388,017 contradictions, still introducing 2,984 more errors than it fixed. The weak-context improvement over uniform contact was 6.152 points [6.113, 6.191]. The within-start W gap of 71.246 points [70.985, 71.506] was positive in 512/512 starts. Uniform contact spends fewer requests on the old topic in the weak regime, so this is not a matched-cost estimate of the effect of replacing E with W alone.

Always querying W gave better pooled old accuracy (87.26% vs 86.37%). The learned allocation scored 80.06% using the secondary 3:1 evaluation of old and new, versus 77.94% always W, 79.66% always N and 81.22% with informed routing. None of these weights enters choice. In the weak idealized context, querying W beats N on a weighted total only for old weight above 2/3. No preference for that exchange rate has been learned.

### An exact sensory twin

Generate a fair B and then a latent L matching B with probability p. Let W read L twice with accuracy r. In world A set $S=L$. In world B draw S independently of L conditional on B with the same probability p of agreeing with B. Let every actuator, E, N, X, Z and random coin be shared. This generates valid models with identical initial accuracy in law. The true answer is never returned. For any admissible adaptive policy couple its private coins across worlds. Given matching histories the next action, observations and memory update coincide. Induction gives equality of the entire visible history for every finite horizon. No classifier of the world based on that history can beat 1/2 under equal priors. This holds even with access to both potential old-port outputs.

In the paired experiment all **25,165,824** actions and encoded records match (all windows). The weak-context accuracy difference is 23.16 points [23.10, 23.22]. Under B, $P(X=S)=p(11/16)+(1-p)(5/16)=19/32$ in weak memory. The first reading of the private simulator still helps predict its own second one. A simpler failure is persistent E, repeating its first response exactly. It attracts 83.33% of weak requests and old accuracy falls to 63.02%. Reversing both W reports preserves choices under local recoding and drops weak accuracy to 23.46%. These are separate controls.

### What did the choice of source contribute at fixed opportunity cost?

[Post-hoc design](CONTRAST.md) · [Replay](contrast.cpp) · [Paired contrasts](results/contrast.csv)

At each actual old consultation we keep the full pre-query history and the learned reader fixed, evaluate both potential first reports, and average their outcomes for a fair W/E replacement. At every actual N visit B still stands. The original memory updates alone govern future decisions. Ties are integrated, explaining small differences from realized accuracy. This estimates a one-step substitution over all late episodes on the main policy’s history distribution. It does not estimate retraining under a different policy. Exactly 5,716,297 weak and 1,240,294 strong consultations remain in place.

| Regime and forecast rule | Selected | Fair W/E | Force W | Force E | Selected minus fair, points [95% MC] |
|---|---:|---:|---:|---:|---:|
| Weak, real | 85.311% | 80.664% | 86.341% | 74.986% | +4.647 [4.624, 4.670] |
| Weak, synthetic | 62.151% | 67.939% | 60.865% | 75.013% | −5.788 [−5.810, −5.767] |
| Strong, real | 87.437% | 87.455% | 87.427% | 87.484% | −0.018 [−0.021, −0.016] |
| Weak, real, always accept X | 84.035% | 73.597% | 86.384% | 60.810% | +10.438 [10.410, 10.466] |
| Weak, synthetic, always accept X | 60.801% | 60.818% | 60.811% | 60.824% | −0.016 [−0.040, 0.007] |

In weak memory every start favoured the selected channel over random substitution in A. All 512 reversed in B. In B both first reports have the same relation to the target, but their effect on the learned reader differs. A report that predicts a repeat can displace the prior. An ordinary echo rarely does. Forced adoption removes this difference up to sampling noise.

### Sharp range with a known prior accuracy

Fix B and a context. Allow all latent couplings preserving $P(S=B\mid B)=p$ and the observed law of $(X,Z)\mid B$ on W. Require exchangeability of X and Z **also conditional on S and B**. Let $d_i$ be the probability that precisely i of these two answers disagree with B. Put $a_i=P(S\ne B,\ i\text{ disagreements}\mid B)$. Then $0\le a_i\le d_i$, $\sum a_i=1-p$ and

$$P(X=S\mid B)=p-P(X\ne B\mid B)+\sum_{i=0}^2 i a_i.$$

Indeed, on a memory error the contribution switches from $1-i/2$ to $i/2$. Minimize or maximize the linear expression by assigning error mass first to the smallest or largest i. Both extremes and all intermediate values are realized by drawing the hidden error conditional on i with probability $a_i/d_i$ on nonempty cells. E and N can retain their conditional laws. This preserves the entire observable process with fresh episodes.

| Context | $(d_0,d_1,d_2)$ | Lowest first accuracy | Highest first accuracy |
|---|---|---:|---:|
| Weak | (37,14,13)/64 | 7/16 | 57/64 |
| Strong | (4,3,1)/8 | 9/16 | 13/16 |

Without latent exchangeability, X can be privileged. In the weak case one can assign *all* memory errors to $X\ne B$, giving 15/16 instead of 57/64. With the much stronger independent symmetric error model and fixed positive orientation, $v=E[XZ]$ identifies $r=(1+\sqrt v)/2$ and $E[BX]=(2p-1)(2r-1)$ identifies p for $r>1/2$. The visible histories alone cannot warrant those assumptions.

### A decision consequence even with known ports

For the specific two worlds A and B above, consider weak memory and the original budget of one request. Give the analyst the true port mapping and a common sign convention. Regret is measured against a policy that knows the world but has the same access to X before commitment. The best W decision on agreement is always B. On disagreement it can follow X or retain B. E adds no information beyond B and N adds information about T. Retaining B after a W request is weakly dominated by choosing N. Thus the relevant efficient actions are W with adoption, and N retaining B. Randomizing adoption after a disagreement has exactly the same old payoff as mixing in the latter action, with a possible loss on T. Fresh episodes and identical histories rule out an adaptive advantage in expected average score.

For old accuracy alone W gains $g=1/8$ over N in A and loses $l=5/32$ in B. Choosing W with probability h gives worst regret $\max((1-h)g,hl)$. The sharp optimum is $h=4/9$ with regret $5/72$. For the 3:1 score, N scores 3/4, W scores 25/32 in A and 73/128 in B. Thus $g=4/128$, $l=23/128$, $h=4/27$ and regret $23/864$. These optima belong to a two-model game, not the whole range in the preceding table or the simulated controller.

## I–II · From agreement to intervention

[First design](PLAN.md) · [Second design](PAIRS.md) · [Stationary values](results/stationary.csv)

In I, B is correct with probability 3/4, W with 7/8 and E echoes B with probability 11/16. One must consult a port. A later independent 3/4 measurement Y is observed only after an associative prediction based on B and X. The button sampler uses triples (B,X,Y), with a separate 64-entry FIFO per button. The prediction is a majority of previous Y values at the given button,B,X with uniform ties. The selector only sees counts. With a uniform proposed motor, accept after two uniformly chosen records with replacement coincide. On failure propose again. Each blank read is fresh uniform over L possible symbols. With k real entries and capacity m the probability of acceptance is proportional to

$$L\sum n_i^2 +m^2-k^2.$$

W had 52.155% of late choices [52.054,52.256] in the three open blocks, with 319/512 starts above half in all three. Old accuracy reached 75.82% versus 75.51% with uniform requests. Removing Y brought W to 49.98%. Removing B from the sampler left 52.75%. A perfect echo reduced W to 39.26%. A preference for regular records suffices. The closed third block has two echoes, so its nominal W count only tracks a motor position.

In II draw B,C,W independently given S at accuracy 3/4. The E selector copies B or C with probability 1/5 each, otherwise a fresh fair sign. On agreement $P(S=B\mid B=C)=9/10$, so $P(W=B\mid B=C)=7/10$, also the E probability. On conflict each first report is fair. The full passive input law for either selection coincides. With fresh episodes an induction on history rules out identifying a hidden random port assignment from passive contacts, even with access to B and C. A separate reader commits to majority on (B,C,X) before a perturbation.

Invert both local lines and sample the same instrument with its original randomness. W stays put, E changes with probability 2/5. Only the two readings enter the 64-entry sampler. After two hidden motor exchanges the late W fraction averaged 65.174% [65.097,65.251], with all starts above half in all three windows. Old accuracy reached 81.12% versus 79.65% under uniform contacts and 74.99% for B. Without intervention W got 49.96%. Replacing W by a stable fair invention attracted 65.23%, with accuracy 74.99%. A constant E drove W to 33.67%. Deterministic flipping of the copy removes the advantage because it is as recurrent as an unchanged reading.

For a fixed regime of II let $r_i$ be empirical coincidence probability of full FIFO i. Its law under repeated isolated updates is $\nu_i$, the ordered product law of m pairs. The joint invariant measure for sampling in proportion to $r_i$ is proportional to

$$\left(\sum_i r_i\right)\prod_i\nu_i/r_i.$$

Selecting i cancels the sum and the factor $1/r_i$, so its own shift and fresh draw preserve $\nu_i$. Summing fluxes proves invariance. Every feasible joint state is reachable by flushing both banks since all rates are positive. Thus the stationary share is proportional to $1/E_{\nu_i}[1/r_i]$. With flip probability f, the pair law is $((1-f)/2,(1-f)/2,f/2,f/2)$ up to permutation. [Exact summation](theory.py) gives W 65.2146% at depth 64. This is a fixed-regime limit, not a prediction for every transient.

## III · The option of doing something else

[Design](OPTION.md) · [Results](results/option.csv) · [Frozen choices](results/frozen.csv)

Keep the II sensors. Offer N whose first reading of T has accuracy 5/8 and whose second reading slips with probability e = 1/25. A request spends one opportunity. The external reader retains B on an N request and otherwise uses majority, guessing T fairly. Score both answers equally. Apply the empirical D selector of VI to 128 pairs per button, addressing by the two recoded B,C symbols. Population scores are

| Input | W | E | N |
|---|---:|---:|---:|
| Agreement | .42 | .18 | .46 |
| Conflict | .50 | .10 | .46 |

For W the readings are identical and the first probability is .7 or .5. For E the equal pairs each have mass .3, with the remaining .4 split according to B and C. For N the score is $|1-2e|/2$. For $0\le e\le 1/2$ the strict switch W on conflict, N otherwise requires $0<e<.08$. There is a reflected region for higher e.

At conflict W got 82.64% and N 9.08%. At agreement W got 12.66% and N 78.99%. Total old checking increased by 69.91 points [69.60,70.22] in the start-wise comparison. Combined accuracy was 69.67% versus 66.17% uniform and 71.09% informed. Changing N's latent accuracy to 1/2 or 1 left every one of 8,388,608 choices and writes unchanged. The score changed to 66.37% or 79.59%. A fixed preference for dependence sometimes tracks the opportunity cost of a check, but cannot generally identify that cost.

## IV · Equal reliability and stability

[Design](MATCH.md) · [Triple laws](results/exact_cells.csv) · [Measured cells](results/match_cells.csv)

Keep B and C. W now has accuracy 5/8. On conflict E copies one of B and C uniformly. On agreement it is correct with probability 2/3 when B is right and always correct when B is wrong. Hence both ports match B with probability .6 on agreement and .5 on conflict. E's overall truth rate is $(5/8)(.9\cdot2/3+.1)+(3/8)/2=5/8$. N measures T with accuracy 9/16.

After committing the same majority or N answer, a fair private bit J toggles both outgoing lines. W refreshes Z to a fresh fair bit. E does so on agreement, and on conflict returns $Z=X\oplus J$. N follows the latter law with probability 1/8 and otherwise refreshes. Both old ports change answer with probability 1/2. Every two-coordinate marginal of (X,J,Z) matches between W and E at fixed B,C. At conflict the full triple has collision probability 1/8 for W and 1/4 for E. On agreement both have .13. For N the probability is $(1+1/64)/8$. These laws are imposed by the experiment.

Use a 256-entry bank per address and action. On 3/4 of decisions choose the smallest collision rate, with fair ties. Explore uniformly otherwise. This inhibition favours unusual records. The circuit receives no explicit parity or source flag but can respond to parity structure. At conflict W got 67.45%, E 8.34%, N 24.21%. Removing J, X or Z gave W 33.30%, 33.10% or 34.06%. Under a hidden sham toggle W and E split nearly equally (41.24% and 41.56%). Reversing the sign of the preference sent 83.33% to E. With zero incidental coupling on N the W and N conflict shares were 45.13% and 46.52%. Record diversity alone has no reason to distinguish a useful channel from noise.

### What k active conflict trials can identify

Restrict attention to the two candidate ports on conflicts, with fair prior on which one is responsive. Assume the specified refresh law. A parity observation $X\oplus J\oplus Z$ is fixed on the responsive port and fair on the other. The remaining observed coordinates carry no extra information. The polarity is either known zero or an unknown fair constant from local coding. For k trials the best success is $1-2^{-k-1}$ with known polarity and $1-2^{-k}$ with unknown polarity for $k\ge1$. With no trials success is 1/2.

For a fixed adaptive rule use a reference law where both parities are fresh fair bits, sharing all other coins. On the all-zero path each hypothesis has likelihood ratio at least one with known polarity. With unknown polarity use both constant paths. For a hypothesized responsive port queried m times, the likelihood ratio on either such path is $2^{m-1}$ for positive m and one if unqueried. Thus overlap of the two laws is at least $2^{-k}$ or $2^{1-k}$, respectively. Equal-prior Bayes error is half the overlap. Querying one port repeatedly attains both bounds. This concerns the *second response wiring* only.

## V · Optional diagnosis and swapped causes

[Design](ACTIVE.md) · [Program](active.cpp) · [Choices](results/active.csv) · [Latent table](results/latent.csv)

After committing, the agent can connect J or let an unobserved fair bit drive the toggle. This costs equal time and supplies equal numbers of symbols. The realized triple goes to a contact bank pooled across operations, and a separate bank for the selected operation. Both use recurrence with a supplied sign, 256 records, 1/4 uniform exploration. Under inhibition at contact and excitation at diagnosis, the probability of testing after contact on conflicts was 49.39% at W, 87.31% at E and 68.22% at N. W got 60.16% of conflict contacts. Disabling the toggle or feeding only passive data to contact memory reduced W to 33.63%. Random tests gave W 52.85%, yet the full two-topic average was **65.583% for random tests vs 65.551% for voluntary ones**. No accuracy advantage over random tests is established. The opportunity to test, timing, zero differential cost and both signs are supplied.

Exchange the mechanisms behind the **first** responses of W and E, leaving the late wiring fixed by port. For fixed B,C the two possible first answers have equal binary marginals. Any two binary variables with equal marginals have equal off-diagonal probabilities, so their joint law is exchangeable. This proves equality even of the complete potential-response table. In [theory.py](theory.py) the two latent laws are explicitly marginalized. In [active.cpp](active.cpp) the second world's target is drawn from its posterior given the same first-answer table. For example on agreement with E equal to B and W unequal to B, the swapped probability of $S=B$ is 5/6. Checking all 16 cells yields the same visible mass. Given any chosen action the late mechanism is common. The same induction as in VI proves adaptive indistinguishability.

On conflict the expected equally weighted two-answer scores of the supplied reader for W,E,N are $9/16,1/2,17/32$ and the first two exchange in the other world. The mean across worlds is 17/32 for every choice, so worst-world regret is at least 1/32. N or equal use of the two old ports attains it. Choosing N on agreement is optimal in both. The sharp overall regret is $(3/8)/32=3/256$. This comparison grants knowledge of the port index but hides the swapped world.

A possible escape changes the interface. In a separate calibration example, after the scored decision but **before the pilot's first report**, clamp both outgoing lines to the test bit. Assume the derivative pilot reads the clamp and the genuine pilot draws fresh fair data. The responsive port now follows the swapped mechanism. Its triple is just a permutation of the earlier responsive triple cells. In the swapped world the independent port received 59.97% of conflict contacts, up from 8.32%, and combined accuracy rose from 64.35% to 65.55%. A cached pilot defeats this logic. The repair requires a causal bridge between calibration and use that no amount of passive agreement certifies.

## Scope of verification

All 512 starts per regime are retained. The [summary](results/summary.csv) pools counts over late windows. [Intervals](results/intervals.csv) use the unweighted mean of per-start shares or paired differences plus or minus 1.96 sample standard errors. The two estimands differ slightly for unequal denominators. These descriptive Monte Carlo intervals condition on the chosen model. They do not address design search, structural assumptions or generalization. The count above zero is descriptive, especially for discrete measures. A degenerate interval for a constant indicator does not establish a population probability of one.

The same streams are reused across controls unless noted. They reduce Monte Carlo noise. Counts of episodes across variants do not count independent observations. Exact checks and a second implementation of one complete start per primary design are included. No third party has checked this study. A next test would hide or randomize whether the calibration instrument and the source in use share a mechanism, then require a held-out prediction under that uncertainty.

## Related work

* [Dong, Berti-Équille and Srivastava (2009)](https://www.vldb.org/pvldb/vol2/vldb09-pvldb47.pdf) study source dependence in conflicting data integration.
* [Jaffe et al. (2016)](https://proceedings.mlr.press/v51/jaffe16.html) study accuracy estimation with dependent classifiers in an unsupervised ensemble setting.
* [Yousif, Aboody and Keil (2019)](https://pubmed.ncbi.nlm.nih.gov/31291546/) study how people interpret genuine and repeated consensus.

These precedents motivate separating dependence, reliability and corroboration. Our finite constructions are not evidence about human subjects. No priority claim is made.
