# Genesis 20.0 · When can an observer tell what it could know?

**Question for review.** Which part of a preference for resolving uncertainty can be learned from raw events, and which part follows from the circuit? Study 19 left an empty trace and a balanced trace with the same one-step prediction. Here we add a choice of one extra measurement. We change the controller, the environment and the test. This is a new construction.

[Protocol](PLAN.md) · [Backup design](FOLLOWUP.md) · [Private observations](WITNESSES.md) · [Executable checks](certificate.py) · [Data and reproduction](README.md)

## 1. Target and scope

Allow one measurement $X$ per round, with retained information $Z$ and future sign $Y$. At fixed $Z=z$ define the gain

$$
G(z)=\operatorname{Var}(\mathbb E[Y\mid X,z]\mid z)
=\mathbb E[(Y-\mathbb E[Y\mid z])^2\mid z]
-\mathbb E[(Y-\mathbb E[Y\mid X,z])^2\mid z].
$$

Expand the squares, or condition first on $X$. This is an analyst's quantity. It measures the usefulness of a specified signal under squared error. The mean is the optimal squared-error prediction. For binary signs, $G$ is four times the reduction for the 0/1 probability forecast under scalar Brier loss. It is different from the change in hard classification accuracy. It can be positive with an entirely known law because a fact about the current case is missing. In particular this experiment does **not** isolate parameter uncertainty or just the value of training on another example.

The actor starts empty. It receives a sensory outcome for the selected case, stores it without computing an error, and sometimes runs internal replays before the next request. There is no correctness input, environmental reward, penalty, differential survival or selection across starts. The future observation supplies real statistical feedback. The update rule, correspondence between signals, memory, timing and directions of the replay tests are supplied by design. Only the local records change with experience.

## 2. A triple that no pair reveals

On each port and round use independent uniform signs $B,C,D,U$, with a fixed hidden port polarity $\sigma$. Set $X=BC$. The observer sees one port chosen **before** the current signs. Within a stable block the following laws hold.

| Role | $Z$ | $Y$ | Given $Z$ alone | $G$ |
|---|---|---|---|---|
| K | $C$ | $\sigma B$ | fair | 1 |
| S | $B$ | $\sigma B$ | certain once polarity is known | 0 |
| F | $D$ | $\sigma B$ | fair | 0 |
| R | $C$ | $\sigma U$ | fair | 0 |

In K, $XYZ=\sigma$. Any two entries are uniform and independent, just as in R. In F the triple is uniform as in R, since conditional on $B$, the product $BC$ remains fair and $D$ is independent. K, S and F share exactly the same external input and outcome law. Swapping K and S or K and F changes only which internal sign survives. No role labels, optimal forecasts, missing-value flags or swap signals enter the actor.

In the primary series there are three blocks of 4,096 decisions with the assignments reversed twice. Port signs stay fixed. The first side alternates across starts. Memory persists. All primary estimates pool the **last 2,048** decisions per block within each of 512 starts. Intervals use the sample standard deviation of these start-level means divided by $\sqrt{512}$, with multiplier 1.96. These are descriptive Monte Carlo intervals. They do not account for design choices, model misspecification or multiple comparisons.

The observer's external instrument predicts the most common sign in the chosen port's two rows for $z$ pooled together, then in the row for $(z,x)$ alone. Each tie is resolved by a fair sign. Both predictions precede the write. They measure accuracy on the selected sample. Comparing forecasters across schedules can therefore change which cases are evaluated.

## 3. What the first readout builds in

For each $(z,x)$ on each port keep the last $m=8$ outcomes, with empty slots read as fresh fair signs. For a uniform port proposal pick a common fair $z$ and independently draw two uniform hint signs and uniform slots with replacement. Accept on equality of the two products $XY$. On a mismatch retry internally without collecting observations. If $\mu_{zx}$ is the signed sum divided by $m$ (empty slots contribute zero in expectation), put

$$
d_z=(\mu_{z,+}-\mu_{z,-})/2,\qquad
r=1+\mathbb E_z d_z^2 .
$$

At fixed $z$ the mean pulse is $d_z$, so equality has probability $(1+d_z^2)/2$. Averaging gives $r/2$. Repeated proposals choose $i$ with probability $r_i/\sum_j r_j$. Each trial accepts with probability at least one half. For balanced hints and a fully learned table the excess rate is the mean gain. In the population, K has rate 2 and R, F, S have rate 1.

**How special is the wiring?** Write an arbitrary common deterministic pulse as $f(x,y)=a+bx+cy+dxy$ on signs. Its expected square of the conditional mean pulse is $a^2+d^2$ in K, $a^2+c^2$ in S and $a^2$ in R. Thus reversing the output cannot give both strict preferences. For direct output we need $d^2>c^2$. Of 16 binary truth tables, two constants fail, each of eight tables with one exceptional entry has $|d|=|c|=1/2$, and the six balanced tables are the two signs of $x,y,xy$. Only $f=\pm xy$ works. The [32 rows](results/wiring.csv) are a census of this narrow class, with signs differing only by relabelling. They are no estimate of spontaneous discovery.

### Why endogenous sampling changes the limit

Hold the law fixed indefinitely. Let $s_i$ be a port's ordered FIFO contents, $T_i$ its kernel per visit and $\nu_i$ its stationary law per visit. A fresh visit changes only that port. Once full, each row contains independent samples from its conditional law. The product of these row laws is invariant under choosing a row and shifting in a fresh sample. Every listed row has positive sampling probability. Flushing every row reaches any feasible full state with positive probability. Consider FIFO order rather than the physical address of a ring pointer. On this support the finite chain is irreducible, and bounded positive proposal rates guarantee filling from empty.

The joint law at decision times is

$$
\pi(s)=A^{-1}\left(\sum_i r_i(s_i)\right)\prod_i\frac{\nu_i(s_i)}{r_i(s_i)} .
$$

Indeed the mass choosing $i$ cancels both the sum and the factor $1/r_i$, leaving the measure $\nu_i$ times fixed factors for the other ports. Applying $T_i$ preserves that term. Summing recovers $\pi$. Integrating the flux of each port gives the limiting share

$$
P_i=\frac{H_i}{\sum_j H_j},\qquad H_i=\frac{1}{\mathbb E_{\nu_i}[1/r_i]} .
$$

This argument needs selection from the old local states, fresh data, and single-port updates. It does not apply directly to the later task with current private signals or to a switch transient.

For saturated R or F, independent $U,V\sim\mathrm{Binomial}(2m,1/2)$ count positive signed pulses in the two contexts. Thus

$$
r=1+\frac{(U-m)^2+(V-m)^2}{2m^2},\qquad
\mathbb E_\nu r=1+\frac{1}{2m}.
$$

With $m=8$ the harmonic rate is 1.059349047894. K versus R has share 0.653733839680, K versus S has $2/3$, and S versus R has 0.485590337890. The last is a small **preference for noise** when both queries are useless. At depth 1 the K share against R is $17/29$. The certificate verifies the latter directly by flux over all 16 saturated R states.

With both ports updating every round the K share becomes $\mathbb E_\nu[2/(2+r)]$. For a mirrored two-port output the equivalent local rates are $1/r_i$, giving share $17/49$ for K at depth 8. With independent replay contexts the square moves outside the context average. K then has rate 1 and the random port has a single contrast based on $4m$ records. See [calculations](results/stationary.csv).

### What the controls say

K received 65.354% against R, 66.657% against S, and 65.346% against F. In each comparison all 512 starts exceeded half in each of their three late windows. On the first decision after the first K/R swap only 167 of 512 requested K. The fraction was 56.03% on decisions 33–64 and 64.34% on 65–128. These are disjoint bins. The system carries yesterday's preference into the new regime.

Blocking writes gave 49.97%, splitting contexts 49.25%, mirroring 34.65%, training on both ports 65.33%. The fair K/R schedule achieved 74.97% correct after the hint compared with 82.68% under replay. A decisive limitation is that denying the forecaster use of the hint leaves **every action** unchanged under shared streams. The action kernel and writes never see that denial. Accuracy drops to 49.99%. Detecting a contingency in stored data suffices to explain the preference. A motive to improve the eventual forecast remains unestablished.

## 4. Two causes that look identical

In the second experiment, on one port the original $X$ is diagnostic but the working copy is lost. On the other the original is intact and the target independent. The actor can ask for one working or backup copy at one port. A closed backup returns the working copy. There is no direct comparison of copies.

**Coupling.** Generate independent fair $Z,Q,Y$. Let the original be $\sigma ZY$ on the recoverable port, $Q$ on the independent port. In both assignments return $Q$ on every closed read. The visible data agree path by path. Starting from the same internal state and policy randomness, the next actions therefore agree by induction for any adaptive policy. With equal priors and no informative earlier history the optimal classification accuracy is exactly $1/2$ at every horizon. If a past open period gave information, closed reads add none, but a prior advantage may persist. In [the paired runs](results/coupling.csv) the opposite-assignment clone starts at each closed block with exactly the same past. All 8,388,608 paired steps agreed. These steps are not independent replications.

### Exact limit with diagnostic access

Consider a **separate classification problem** with a stable assignment, equal priors and a fresh start. One port's restored triples give a constant product $XZY$ with a fair unknown sign, the other yields independent fair products. The observer knows these two laws and must name the structured port after $n$ diagnostic reads. The minimum error is $1/2$ at zero and $2^{-n}$ for $n\ge1$, even with adaptive choice of port.

* Achievability. Read one fixed port every time. Call it structured if all products agree, otherwise choose the other. Under noise the mimic probability is $2^{1-n}$, with prior weight $1/2$.
* Converse. Under reference law $Q$ both ports are noise. For the same policy the likelihood ratio $L_i$ for port $i$ being structured is 1 if unvisited, $2^{k_i-1}$ if its $k_i>0$ products agree, and 0 otherwise. Action probabilities cancel, including for random adaptive policies. The product $L_0L_1$ is itself the likelihood ratio for a world with both ports structured and independent hidden signs. Thus $\mathbb E_Q L_0L_1=1$. Both ratios are bounded by $2^{n-1}$. The equal-prior Bayes error is $\tfrac12\mathbb E_Q\min(L_0,L_1)\ge 2^{-n}$. With a known polarity the upper bound on the ratios is $2^n$ and the same proof and matching strategy give error $2^{-(n+1)}$.

[Dynamic programming](certificate.py) checks the unknown-sign optimum through 20 reads. The controller never outputs a diagnosis or implements this ideal decision rule. In particular, 96.875% at five reads is a benchmark, not an observed success rate.

### Which read does the controller request?

The four available routes have separate traces. When open there is one K-like route and three noise-like routes. Its limiting share is $2/(2+3H_R)=0.386246000568$. In successive late windows the share for the recoverable side's backup was 24.88%, 38.56%, 38.70%, 25.05%, 38.52%. Availability went closed, open, swapped while open, closed, and open with the original assignment. On the first decision after closure 194 of 512 still chose the old backup. By rounds 65–128 this was 8,408 of 32,768 (25.66%). Automatic use of the backup leaves a two-port problem.

Now fix **both outside laws** as perfectly predictable given the original hint. Corrupt only one internal copy. Learning from retrieved hints gives 65.39%, 65.33%, 65.43% allocation to the intact side as damage moves and returns. Writing original hints instead gives 50.02%, 49.97%, 50.02%. Blinding only the output forecaster leaves the first allocation unchanged. Credit is limited to the stage recorded by memory.

## 5. Does the agent need this particular answer?

The third experiment is exploratory. Each trial has two fresh independent cases, one of each colour. Let a fair secret $\theta$ generate two private signs, conditionally independent and each correct with probability $4/5$. The optional hint discloses $\theta$. The outcome in one colour is $\theta$ and in the other a fresh coin. Hidden fixed sign flips on wires relabel all these variables. Until the outcome, the two colours have identical input laws. The signs in this section are decoded for analysis only.

The actor now uses the **current** private pair as an address, without a supplied agreement flag. Each colour and ordered address has its own FIFO of 64 observed hint-outcome pairs. On conflict the secret is fair. On agreement it matches with probability $16/17$. At the predictable colour the signed gain is 1 on conflict and $64/289$ on agreement. The other colour has zero population gain in both cases.

### A different designed replay

At a nonempty address choose between two equally likely branches. In one, take a random record and compare its outcome with an independently drawn outcome at the same hint. Accept equality. In the other, accept disagreement between two independent records without matching the hint. Sampling is with replacement. Empty addresses accept with probability $1/2$.

Let $\mu_x$ be the conditional mean outcome and $\mu$ the overall mean under the **empirical** table. The acceptance probability is exactly

$$
\frac12\frac{1+\mathbb E_x\mu_x^2}{2}+
\frac12\frac{1-\mu^2}{2}
=\frac12+\frac{G}{4}.
$$

Consequently $r=1+G/2$ even for a one-sign table. The circuit estimates no explicit loss, but its design supplies an exact preference for empirical explained variance. This is an implicit information criterion. Finite empirical gain need not equal future gain.

At population frequencies the chance of taking the conflicting over the agreeing case of the same regular colour is $289/503$. Against a noise case the two probabilities are $3/5$ and $321/610$. These follow from the known observation law and the replay rule alone. The endpoint with reliability 1 in [the sensitivity table](results/private_law.csv) is a limit, since conflict then has probability zero.

### Actual choices and a frozen comparison

* During the final 4,096 free decisions the linked controller requested the regular colour 59.75% of the time on conflict and 52.36% on agreement. The mean within-start difference was 7.39 percentage points (approximate 95% Monte Carlo interval 7.25–7.54). The equal-weight assembly gave 65.40% and 65.16%. The linked version better discriminates states of personal evidence. Its raw fraction of requests for the regular colour is lower.
* After training, freeze each table and offer two copies of the **same colour** with the same first sign but opposite second signs. Compute the exact conditional choice probabilities without changing any record. Average the two orientations equally. The linked rule allocated 57.36% to conflict (57.29–57.43), and 50.006% on the noise placebo. Both orientations favoured conflict on the regular colour in 512 of 512 starts. The original readout gave 50.29% and 48.43%. Frozen comparisons are interventions on inputs to the readout, not extra training samples.
* Independent calibration with 64 examples per address yielded 57.41% for the linked rule. Presenting 256 examples on conflicting addresses and 64 on agreeing ones yielded 57.37%. Only the last 64 are kept. This controls past exposure while holding the final capacity fixed.

### Exact finite calibration result (post hoc)

Under independent calibration, write $K_c\sim\mathrm{Bin}(n,1/2)$ and $K_a\sim\mathrm{Bin}(n,16/17)$ for counts of one appropriately oriented hint in the regular colour. The two counts are independent. Relabelling does not change either rate. For $n\ge1$ the original replay has rate 2 when both signs occur and $5/4$ if one is missing. Thus its conflict share is

$$
\frac12+\frac{3}{26}\left[(16/17)^n+(1/17)^n-2^{1-n}\right].
$$

All of this finite preference comes from missing signs. It vanishes as the sample grows. On the noise placebo the equal-weight version can even favour agreement. With both hint signs present, the expected excess rate conditional on their counts is $(1/k+1/(n-k))/4$ under independent outcomes. A small group can create a large spurious contrast.

For linked replay set $r(k)=1+2k(n-k)/n^2$. The exact share is the binomial double sum of $r(K_c)/(r(K_c)+r(K_a))$. At $n=64$ the two exact values are **50.2383% and 57.3870%**. These are predictions for independent calibration, not an assumption of independent records at a stopping time under free sampling.

In fact the linked share is strictly above half for every $n\ge2$ and every reliability strictly between $1/2$ and 1. To see this, write $p>1/2$ for the posterior on agreement. For $D=|K-n/2|$ the likelihood ratio of the folded binomial under $p$ relative to $1/2$ is

$$
[4p(1-p)]^{n/2}\cosh\!\left(D\log\frac{p}{1-p}\right).
$$

It increases strictly with $D$, which has at least two support points. Hence agreement puts strictly more mass toward large distances in the sense of stochastic order. Since $r$ decreases strictly with distance, replacing the second of two independent conflict rates by an agreement rate strictly increases the mean share from $1/2$. As $n$ grows, bounded convergence gives the population expression. This proof assumes independent calibration of the two addresses.

## 6. Attempts to break the interpretation

**Rare input.** Let $Y=XZ$ with $\Pr(X=+)=1/64$, independently of fair $Z$. Compare with a balanced hint whose product with $Z$ predicts the outcome with a 25% flip probability. The rare hint gains only $63/1024$ against $1/4$. The original equal-weight rule still allocates $8/13$ to it in the population. At depth 8 the stationary prediction is 60.97% and [the run](results/stress.csv) gave 61.01%. Making the first hint balanced increased its gain to 1 but changed observed selection to just 60.94%. The linked population rule gives $2111/4415$ (47.81%) to the rare hint. This last number is an analytic comparison only.

**Hidden context.** Multiply the diagnostic product by an independent unobserved fair sign. The measured first-port share falls to 50.004%. Include that sign in the address, giving four contexts, and it rises to 65.335%. This is a change of available information. No algorithm can recover the missing fair bit from the original observations.

**Physical interpretation.** Theorems refer to the stated probability models. Simulations use seeded pseudorandom numbers. For any finite horizon, a random tape sampled in advance and replayed deterministically conditional on the tape can duplicate the law of online draws. The tests cannot establish fundamental physical randomness, subjective ignorance or autonomous curiosity. They support learning which available observation is informative relative to a particular memory.

**Next discriminating test.** Separate access to a current secret from learning a reusable law. Offer equally accurate immediate forecasts while allowing one observation to improve predictions on future independent cases. Test transfer to fresh addresses and change whether the information can be used after storage. The present output knockout predicts a failure if only the downstream consumer changes. Any new success should be compared with the same trace algorithm and with an explicit information criterion.

## Context and checks

* [Hüllermeier and Waegeman (2021)](https://link.springer.com/article/10.1007/s10994-021-05946-3) review meanings of epistemic and aleatoric uncertainty. Here reducibility is relative to the available information and actions.
* [Nguyen, Destercke and Hüllermeier (2019)](https://arxiv.org/abs/1909.00218) discuss epistemic uncertainty sampling. Our single-case measurements and replay circuit differ from selecting labels for classifier training.
* [Osband et al. (2022)](https://proceedings.mlr.press/v180/osband22a.html) motivate looking beyond marginal predictions. The matched-pair construction here is an elementary finite example.
* [Murphy (1973)](https://journals.ametsoc.org/configurable/content/journals%24002fapme%24002f12%24002f4%24002f1520-0450_1973_012_0595_anvpot_2_0_co_2.xml) provides background on resolution in probability scores. The replay identity follows directly by binary sampling.

The three dated Git commits fix different stages, with findings from earlier stages informing later designs. The finite-table proof and further algebra are retrospective. The second implementation and certificate are internal checks by the same AI-assisted project. No independent peer review or priority claim.
