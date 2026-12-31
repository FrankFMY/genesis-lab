# Can a choice bias for future control arise from reciprocal memory?

**Genesis 17.0 · 31 December 2026 · Technical note**

[Protocol published before data collection](https://github.com/FrankFMY/genesis-lab/blob/90a1019f279e8274abba7e00bf828e6f636ca3ab/studies/17/PLAN.md) · [Data](results/) · [Reproduction](README.md) · [Standalone certificate](certificate.py)

**Result.** In a binary switching task with equal-duration routes, a controller initially indifferent between two tags acquires a small preference for the tag that lets its next command determine a later motor bit. The bias persists under autonomous sampling for every memory length $m\ge2$. The same statement holds in an exploratory model that treats the four recorded coordinates symmetrically. In both cases the calculation reduces to similarities between past records. A noisy working controller can lose to a disconnected imitation. This is a result about an induced policy, with no evidence of an autonomous value distinct from the policy's mechanism.

## 1. Timing, inputs and mechanical neutrality

A neutral tag A and a neutral tag B appear on opposite sides in a fresh random order at each decision. The controller picks one. Only then does its motor generate a fresh fair command $U$. An independent fair source produces $X$. Each tag routes one bit to each of two registers. One routing gives $(Y,Z)=(U,X)$ and the other $(X,U)$. After one delay the controller emits $Y$ as its next action. $Z$ is external. The secondary action has no payoff or effect on the next trial except for what is recorded in memory.

The intervention of interest holds $X$ fixed and toggles $U$. In either room exactly one register changes. The pair $(Y,Z)$ has the same uniform distribution in both rooms. The transmitted bit always has one bit of capacity to the pair. Only one tag transmits it to $Y$. The command is generated internally by a random source. The controller does not plan its value or choose a desired output. Control here means **interventional capacity of the motor channel**.

There are no points, selective reproduction, deaths, ranks, losses, differing path lengths, dwell times, branch counts, or diagnostic samples made available before the decision. The controller never receives the role of either tag as a label. It has bounded, deliberately provided memory. The role of the motor register is imposed in the first experiment. Section 4 removes the special status of that register in the memory rule. Both experiments retain explicit internal wiring.

## 2. Two local updates

Each tag has a first-in first-out bank of $m$ records, initially empty. A new record goes only into the selected bank. Empty slots contribute zero. For the primary version the record is $(U,Y)$. At every decision generate a fresh random function $F$ assigning independent fair signs to distinct records. Share this function across both banks. Define $s_j=m^{-1}\sum_{x\text{ in bank }j}F(x)$. The same record always has the same sign within a decision.

Choose a provisional tag $D$ fairly. Generate a spin $H\in\{-1,+1\}$ with mean $g_1s_D$. Then generate the final tag spin $J$ with conditional mean $g_2 H(s_A-s_B)/2$, coding A as $+1$. The two threshold draws are independent. Primarily $g_1=g_2$ is a single fair sign. The controller implements these updates with local thresholds. It never evaluates capacity, a correctness label or a squared score.

### Proposition 1 · What the circuit computes

Conditional on the responses and gains, averaging over $D,H$ gives

$$
P(A\mid s_A,s_B,g_1,g_2)=\tfrac12+\tfrac{g_1g_2}8(s_A^2-s_B^2).
$$

Write $n_{ji}$ for the number of copies of trace $i$ in bank $j$. Since different signs are orthogonal in expectation,

$$
Q_j=E_F s_j^2=\frac{\sum_i n_{ji}^2}{m^2},
\qquad p=P(A\mid\text{banks})=\tfrac12+\tfrac18(Q_A-Q_B).
$$

This is the same second-moment identity used in random-sign streaming sketches. It explains the mechanism. A joint sign reversal preserves the effect. Independent signs cancel it and reversing only one sign flips it. No positive sign was selected among successful individual tables. **Tying the two gains is itself a directional architectural assumption.**

For $m$ independent observations per bank from distributions $P_A,P_B$, put $C(P)=\sum_x P(x)^2$. Pair the records with themselves and with different visits. Then

$$
E[p]=\tfrac12+c_m(C(P_A)-C(P_B)),\qquad c_m=\frac{m-1}{8m}.
$$

With self control the records are uniform on two symbols. With external control they are uniform on four. At $m=4$, $E[p]=67/128$. For uniform $q$-ary commands with a bijection versus an independent uniform output the difference of concentrations is $(q-1)/q^2$. Uniformity and independence are assumptions.

### Balanced controls

| Stored trace or intervention | Probability of A | What changes |
|---|---:|---|
| $(U,Y)$ | 67/128 | A controls the next motor bit |
| $(U,Z)$ | 61/128 | Memory points at the other register |
| $Y$ alone, $(U,Y,Z)$, or $(U,X,Y,Z)$ | 1/2 | Information supplied to the same decision rule |
| Both gains reversed | 67/128 | No effect on the product |
| One reversed | 61/128 | Opposite direction |
| Independent gains | 1/2 | No signed correlation |
| Coded responses inverted in either room | 67/128 | Any fixed relabelling of its symbols |
| Future actuator disconnected after exposure | 67/128 | The remembered route survives a change invisible at choice |
| Both actuators externally replaced throughout | 1/2 | No command effect on either motor |
| Fair changing mask on $Y$, omitted or recorded | 1/2 or 131/256 | Context is needed to recover the relation |

The old tag keeps probability $1/2+(m-1)(m-2k)/(32m^2)$ after reversing both roles and replacing $k$ observations **per bank**. Mixed old-new pairs cancel between the banks. This controlled schedule differs from the free run. A familiar tag that moves with a newly announced routing retains $67/128$ accuracy on fresh sides. A hidden swap gives $61/128$ and an uninformative tag gives $1/2$. This test moves the learned tag. It does not show semantic interpretation of a new instruction. See [cue assignments](results/cues.csv), [exposure controls](results/effects.csv) and [balanced reversal](results/switch.csv).

## 3. Free choice and adaptive sampling

Start empty. Run 32 choices and switch the meaning of the tags with no reset. The trial-33 decision uses exactly the history that would have been used for the next unswitched decision. The switch changes which answer counts as a success. Trials 33 to 64 supply new experience, followed by trial 65. In [flow.py](flow.py), every reachable pair of labelled queues has weight propagated by $p$ or $1-p$ and by the corresponding observation law. The code groups histories related by symbol permutations preserving both laws. We checked the resulting curve against an ungrouped calculation. All propagation uses integer counts. Rounded values below are probabilities of selecting the tag that **currently** controls the future action.

| Decision | Standard | Four-coordinate extension |
|---|---:|---:|
| 1 | 50.0000% | 50.0000% |
| 32 | 52.3328% | 50.2908% |
| 33 | 47.6672% | 49.7092% |
| 37 | 50.0146% | 50.0019% |
| 65 | 52.3328% | 50.2908% |

At trial 33, if the assignment had stayed fixed, the primary probability would have been 0.523327870123. With independent gain signs it stays at one half. With opposed signs the pre-switch direction reverses. A separate exhaustive calculation holds one of the 16 functions fixed for life. With each fixed output encoding six give positive bias, four negative, six zero after 32 decisions before reassignment and again at decision 65. Only two favour control under both binary polarities in the balanced design, the two complementary parity tables. Averaging the frozen population and using fresh projections on each decision give different trajectories because frozen histories depend on their table.

### Theorem 1 · Stationary bias for every finite memory

With fresh projections and tied gains, the limiting probability of visiting the self tag is strictly above one half for every integer $m\ge2$. At $m=1$ the stationary probability is exactly one half. This holds separately in the primary model and in the four-coordinate model below for independent retention probability $1/2$.

**Why sampling bias matters.** Once full, a bank with low response may go unvisited longer. Its contents at a random time need not be distributed like a fresh independent sample. In both models, for two observations $x,y$ let $K(x,y)$ be the probability that they receive the same input to the random sign function. Thus $K$ is equality for the primary model. Let $a,b$ be the average within each full bank of $K$ over the $m(m-1)$ ordered pairs from different visits. The diagonal terms cancel, giving

$$
p=\tfrac12+c_m(a-b),\qquad l=\tfrac12-c_m\le p,1-p\le\tfrac12+c_m=h.
$$

On their finite supports the full banks form an irreducible, aperiodic chain. Every required append has positive probability and constant histories permit a self-loop. The empty initial slots disappear almost surely. Work in the unique stationary distribution and let $r=E[p]$.

**Visit-time identity.** Conditional on selecting A, its pre-append queue has the product law of $m$ independent A observations. To see this, write $L_A$ for the always-append kernel. Stationarity gives $E[p(L_A f-f)]=0$ for every function of the A bank. Thus its law weighted by $p/r$ is invariant under $L_A$. Exactly $m$ forced appends erase the initial bank, so this invariant law is the product law. The analogous identity for B uses $(1-p)/(1-r)$. No independence between the two queues at decision time is assumed.

**First proof for the primary model.** Product-law means are $\mu_A=1/2,\mu_B=1/4$. Thus $E[a]\ge r\mu_A/h$ and $E[b]\le(1-r)\mu_B/l$. Substitution shows

$$
r \ \ge\ \frac{1/2-c_m\mu_B/l}{1-c_m(\mu_A/h+\mu_B/l)} > 1/2.
$$

The denominator is positive and $\mu_A/h>\mu_B/l$ since $h/l<2$. The upper bound in [stationary.csv](results/stationary.csv) interchanges $l,h$. For $m=4$, lumping by equality patterns gives $8\cdot15=120$ states. Fraction-free elimination and exact balance verification give $r=0.5233276770118046\ldots$.

### A bound for the smaller effect

Let $C=\operatorname{Cov}(a,b)$ in stationarity. Expanding $E[pa]=r\mu_A$ and $E[(1-p)b]=(1-r)\mu_B$ gives the exact identity

$$
(r-\tfrac12)\left(1+\frac{2c_m^2 C}{r(1-r)}\right)
=c_m\left[\mu_A-\mu_B-c_m\left(\frac{\operatorname{Var} a}{r}-\frac{\operatorname{Var} b}{1-r}\right)\right].
$$

The factor on the left is positive since $|C|\le1/4$, $c_m<1/8$ and $l>3/8$. Write $v_A=\operatorname{Var}_{iid} K(X_1,X_2)$. In both models the conditional mean of $K$ given either observation is constant on its support. Two distinct unordered pairs have zero covariance under independent sampling, even if they share one index. The product-law variance of $a$ is therefore $2v_A/[m(m-1)]$. Weighting by $p/r$ as above yields

$$
\frac{\operatorname{Var}a}{r}\le\frac{E[(a-\mu_A)^2]}r\le\frac{2v_A}{l m(m-1)}.
$$

The bound for B is identical with the labels exchanged. Consequently the stationary bias has the sign of a positive contrast whenever $\mu_A-\mu_B>v_A/(4lm^2)$. The correction to $r=1/2+c_m(\mu_A-\mu_B)$ is $O(m^{-2})$ for these windows.

## 4. A controller without a designated pair of inputs

**Exploratory extension.** A and B connect $U$ to left or right register $L,R$ and the independent source $X$ to the remaining register. At birth an independent internal selector picks which register produces the controller's next emitted action $V$. Only this selector is toggled at reversal. The environment and its paths stay fixed. The memory mechanism observes $(U,L,R,V)$ and has no access to the selector's identity. At each decision it independently retains each coordinate with probability $t$, using one mask across all records in both banks. It assigns a fresh sign to each masked word. No coordinate has a privileged retention probability. The measurement boundary still includes a copy of the motor emission and excludes the independent source.

For Hamming distance $d_H$, $K(x,y)=(1-t)^{d_H(x,y)}$. Write $z=1-t$. Each recorded bit is a copy of one of two independent bits. The multiplicities of these sources are 3 and 1 on a matching tag, and 2 and 2 on the other. Therefore

$$
\mu_A=\frac{(1+z^3)(1+z)}4,\qquad
\mu_B=\frac{(1+z^2)^2}4,\qquad
\mu_A-\mu_B=\frac{z(1-z)^2}4.
$$

This is strictly positive in the balanced design for $0<t<1$. At $t=1/2$ the kernel values from any fixed observation are equiprobably $(1,1/2,1/8,1/16)$ or $(1,1/4,1/4,1/16)$, respectively. Their means are $27/64,25/64$ and variances $571/4096,531/4096$. The contrast $1/32$ exceeds $v_A/(4lm^2)$ for every $m\ge2$ because $v_A<3/16$. This proves the second part of Theorem 1. For $m=4$ the rigorous stationary interval from [blind_bounds.csv](results/blind_bounds.csv) is approximately $[0.50236407,0.50349007]$ rounded outward. The number 0.502907856134 is the rounded finite-time result at trial 65, not the exact stationary value.

In [blind.py](blind.py) the label of the port reached by $U$ is placed first within each tag for arithmetic. This preserves within-tag distances even across reversals. Complementing all four bits of all observations in one bank preserves those distances and the append laws. The dynamic program lumps these complements. [blind.cpp](blind.cpp) simulates the original ports directly.

### An observational boundary that changes the conclusion

| Available evidence at $m=4,t=1/2$ | Balanced probability of self control |
|---|---:|
| Four slots $(U,L,R,V)$ | 515/1024 |
| Also record the source $X$ | 1/2 |
| Add one copy of the register that does not drive V | 1/2 |
| Add two copies of that register | 1021/2048 |

With the source added, both assignments have source multiplicities 3 and 2. There is also an exact symmetry under free choice. Exchange the command and source in every episode and exchange tags. The two port values and V can stay unchanged. In a five-coordinate record this transformation just permutes the recorded command and source positions. It preserves probabilities and exchanges which choices count as successes. Its involution pairs all histories, including those spanning a reversal. Thus the mean is exactly one half for this symmetric controller. More generally, the same pairing works for a tag-equivariant policy whose law is invariant under that input permutation. It does not rule out an agent that distinguishes its own interventions.

A disconnected clone could still record the same $(U,L,R,V)$ but drive a different, unobserved motor from a fresh coin. If $V$ is just an unused copy, every choice remains the same. The bias identifies redundancy in recorded motor consequences. It cannot certify that those consequences matter to the device.

## 5. Robustness to nonlinear response functions

**Theorem 2 · Balanced, binary, independent episodes.** In the primary two-coordinate experiment replace the two linear mean responses by any odd, nondecreasing functions from $[-1,1]$ to $[-1,1]$, keeping the common sign. For any positive integer $m$ and the uniform projection ensemble, mean choice of the self tag is at least one half. Strict increase of both functions on the relevant grids gives strict advantage for $m\ge2$. The assertion is about balanced exposure. It makes no claim for general nonlinear controllers under endogenous sampling.

**Reduction.** On finite grids an odd nondecreasing function is a nonnegative combination of odd steps $\mathrm{sgn}(x)\mathbf1_{|x|\ge t}$, with thresholds at positive grid values. The advantage is bilinear in the two functions. It suffices to check a pair of steps. Let $a,b$ count positive projections of the $m$ traces on each side. Let $R(a)$ denote the first step applied to $(2a-m)/m$. Thus $R(m)=1$. For the second threshold $j/m$ define

$$
G(a,b)=(R(a)+R(b))\operatorname{sgn}(a-b)\mathbf1_{|a-b|\ge j}.
$$

Choice advantage equals $E[G]/4$. Let $D\sim\mathrm{Bin}(m,1/2)$ and $B\sim\mathrm{Bin}(m,3/4)$ be independent. The four signs of the projection table split into two signs on the live support and two on the complement. In six tables the positive probabilities on the two supports agree and the antisymmetric average vanishes. Simultaneous sign reversal leaves $G$ unchanged. The remaining ten contribute

$$
16 E[G]=2 E[G(m,D)]+4 E[G(m,B)]+4 E[G(D,B)].
$$

Put $u=m-j$ and $w(b)=1+R(b)$. To bound the last expectation, group the two orderings of the counts. Pair $(a,b)$ with $(b,a)$ for $a\ge b+j$. Writing $D_b,B_b$ for the masses, the paired coefficient $D_aB_b-D_bB_a$ is nonpositive because $B_b/D_b=3^b/2^m$. As $R(a)+R(b)\le w(b)$, each paired product is at least $-D_bB_a w(b)$. Thus it suffices to show

$$
\sum_{b=0}^u D_b w(b)
\left[\tfrac12+B_b/D_b-\Pr(B\ge b+j)\right]\ge0.
$$

The bracket and $w$ are nondecreasing. By nonnegative covariance of nondecreasing functions of one scalar under the truncated $D$ law, it suffices that the same sum with $w=1$ be positive. With $J=m-B$, the condition is

$$
\Pr(D+J\le u)<\tfrac12\Pr(D\le u)+\Pr(B\le u).
$$

**Integer and analytic check.** For $1\le m<128$ the standalone certificate verifies the stronger range $0\le u\le m$ with denominator $8^m$. For larger $m$ split at $u_0=\lfloor5m/8\rfloor$.

* On $u\le u_0$ the ratio $\Pr(D+J\le u)/\Pr(D\le u)$ increases weakly. Indeed the point-mass ratio is a mixture of $\binom{m}{b-k}/\binom{m}{b}$, nondecreasing in $b$ with negative lower indices treated as zero. The cumulative ratio is its running weighted mean. At $u_0$ the denominator is at least $1/2$. The numerator is at most $28/m$ by Chebyshev's inequality, since $D+J$ has mean $3m/4$ and variance $7m/16$. The ratio is at most $56/m<1/2$.
* For $u>u_0$, $\Pr(D\le u)\ge1-16/m$. Compare $D+J$ and $B$ with normal laws of the same mean $3m/4$, with variances $7m/16$ and $3m/16$. Each is a sum of $m$ iid variables, pairing independent summands for $D+J$. The standardized third absolute moments are at most $5/\sqrt7$ and $\sqrt3$, respectively, by bounding one absolute factor by the maximum deviation. The iid Berry–Esseen inequality with constant $1/2$ bounds the sum of errors by $(5/\sqrt7+\sqrt3)/(2\sqrt m)$. The two normal CDFs differ by at most $(\sqrt{7/3}-1)/\sqrt{2\pi e}$, by integrating the standard normal density between $x$ and $\sqrt{7/3}\,x$ and maximizing $|x|\phi(x)$. The total is less than $0.30$, while $(1-16/m)/2$ is at least $7/16$.

The inequality is strict. An extreme pair yields positive advantage whenever $w$ is nonzero somewhere in the truncated interval. For $m\ge2$ the first response with its threshold at 1 and the second at $1/m$ have this property. Strictly increasing grid responses put positive weight there. This proves the claim. The finite sweep in [nonlinear.csv](results/nonlinear.csv) checks 45,232 threshold pairs through $m=64$, with 33,264 positive, 11,968 ties and zero reversals. The finite sweep is separate from the CDF certificate.

## 6. Causal failures and a restricted repair

**Common cause.** A fair suggestion $X$ normally drives both the command and a passive bit. A private independent flip $I$ with rate $f$ gives $U=X\oplus I$. The live route outputs $U$ up to a fixed polarity. The passive route outputs $X$ up to another polarity. In this experiment we compare the target channel only. Under intervention on the final command with $X$ held fixed the passive route is disconnected. For $f=0$ the same observations are compatible with both causal directions.

With balanced histories the advantage is $c_m f(1-f)$. At $f=1$ even a completely ineffective inverse copy looks perfectly linked. For a live route additionally flipped with independent probability $e$, the advantage becomes

$$
c_m\{f(1-f)-e(1-e)\}=c_m(f-e)(1-f-e).
$$

For $e=1/4,f=0,m=4$, the genuine channel loses with choice probability $247/512$. Both marginal output distributions are fair. This is an actual inversion at positive interventional capacity. [The two-dimensional grid](results/conflict.csv) also gives the zero boundary.

**Information benchmark.** Under equal priors, independent fair fixed polarities per tag and noiseless live operation, the best possible accuracy from paired histories with the same private flip schedule is

$$
1-\frac{f^m+(1-f)^m}{2}.
$$

If the schedule contains both values, only the live tag has a constant output relative to the final command. If the schedule is constant, averaging over polarities makes both hypotheses identical. In this benchmark the observed record is the command and output history with the intervention schedule available. At four observations and $f=1/2$ this gives $15/16$, whereas the circuit gives $67/128$. One number measures identifiability and the other measures policy.

### Theorem 3 · Neutrality across passive outputs

**Exploratory design change.** Keep balanced independent samples, $m\ge2$, fresh projections and a fair command randomized independently of hidden causes. Let $P_0,P_1$ be the two output distributions under setting the command to 0 or 1. Ask that any two passive channels, with $P_0=P_1$ within each channel but arbitrary output marginals, give a tie. Allow any fixed distribution over sign tables, independent of the banks.

Writing $z_y=(F(0,y)+F(1,y))/2$, the table-dependent part of the mean score for a passive law $p$ is $E_F(\sum_y p_y z_y)^2$. Equality for point masses and every equal mixture implies $E_F(z_y-z_{y'})^2=0$ for every pair. Thus each supported table has the same column sum at every output. Conversely that condition suffices. Since entries are signs, such a table is constant or has $F(1,y)=-F(0,y)$ for all $y$. For binary outputs only XOR and its complement among these six tables can contribute a nonzero contrast. This necessity is specific to the stated projection family and neutrality criterion.

Draw independent fair $R_y$ and set $F(u,y)=(-1)^u R_y$. The score term becomes $\|P_0-P_1\|_2^2/4$. Against any passive channel the choice probability is therefore

$$
\tfrac12+\frac{m-1}{32m}\|P_0-P_1\|_2^2.
$$

On a binary grid with each of $p_0,p_1,p_{\rm passive}$ in steps of $1/8$ there are 648 comparisons with unequal live rows and 81 with equal rows. In the 648, the unrestricted rule wins 344, ties 16 and loses 288. The constrained rule wins 648 and ties on the other 81. These are exact directions of the mean, **not 648 flawless actions**. The mechanism still requires true private randomization. If $U$ is observationally confounded, centring alone does not identify a causal effect. This is a designed repair and cannot be counted as spontaneously acquired.

## 7. Numerical audit, limits and prior work

The primary simulations have ten conditions with 200,000 trajectories each. Two exploratory conditions have one million each. There are 65 decisions per trajectory, for 260 million decisions across four million trajectories. No trial is used as an independent replicate of the previous trial. At a fixed time, trajectories provide distinct Monte Carlo draws. A marginal check at 780 time-condition cells found the largest discrepancy at the inverted encoding on trial 24. It was 105,568/200,000 versus 0.523332940015, or 4.036 marginal standard errors. We retained that discrepancy. A post-hoc independent generator and paired recoding check gave 522,660/1,000,000 at the same time. Swapping the table inputs together with the output encoding gave zero paired disagreements across 24 decisions per trajectory. The follow-up shares random numbers across the two polarities by design. It does not enter the four-million total. The five-standard-error regression check is a diagnostic added during analysis. No significance decision rests on it.

**Limits.** The source of a free random command, FIFO capacity, identity of an actuator, common signs, sensor boundary and two-step update are supplied. A stable choice bias emerges within these assumptions. The result is consistent with a preference for familiar traces. No independently specified test here identifies an intrinsic value, subjective experience, survival drive or ability to use options to pursue an independently formed end. A more discriminating next experiment would let the system buy a reversible intervention with a delay, match the entire distribution of its passive evidence, and test whether it continues to sample for causal discrimination once uncertainty is resolved. An explicit cost or scientific score must be kept separate from any signal given to the controller.

**Context and dependencies**

* [Elsner & Hommel, 2001](https://pubmed.ncbi.nlm.nih.gov/11248937/) relate learned action effects to later action selection. [Karsh & Eitam, 2015](https://doi.org/10.1016/j.cognition.2015.02.002) examine effects of agency on choice. The binary model is not a study of human subjects.
* [Der & Martius, 2015](https://arxiv.org/abs/1505.00835) study sensorimotor self-organization by plasticity. [Devine et al., 2024](https://doi.org/10.1016/j.cognition.2024.105742) distinguish sources of choice preference. No result here establishes priority over this literature.
* The sign-projection identity is standard. See [the second-moment sketch](https://people.csail.mit.edu/ghaffari/AA17/Notes/S12.pdf). The independent and identically distributed Berry–Esseen constant used in Section 5 follows from [Shevtsova, 2011](https://arxiv.org/abs/1111.6554).
* The conditional motor channel differs from the original noisy panel and wire walk in [Genesis 16](https://github.com/FrankFMY/genesis-lab/tree/9003d68e89ff5deaf8ac6482b602726d403d76d9/studies/16). This study changes the model and does not solve a general causal inference problem.

All proofs, programs and simulations here are project-internal. An external check of the visit-time argument and nonlinear reduction would be especially useful.
