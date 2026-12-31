# Can a preference for future options be a property of the wiring?

**Genesis 16.0 · Technical note · 31 December 2026**

A first-passage process orders every pair of deterministic menus of different sizes given a common, sufficiently slow exit rate. The constant 4 in a $c/q$ rate bound is sharp. A different construction with a two-bit local map passes a stronger invariance test. All successful maps in that class can be classified with a small finite certificate. Both effects admit direct mechanistic explanations. Neither identifies a utility function or its origin.

[Scope and plan](PLAN.md) · [Data and reproduction](README.md) · [Standalone certificate](certificate.py) · [Walk](walk.py) · [Raw tables](results/)

## 1. What is available in the future?

Pick a room before a fresh independent uniform context $C$ in $\mathbb Z_q$ is revealed. Then a button $a$ would light $Y=C+f(a)$ modulo $q$. There are $q\ge2$ buttons and $q$ lamps. Both maps are fixed. The endpoint of our experiments is the room decision. There is no task requiring correct use of a button and no reward, loss, fitness, survival event, training or optimization in the device.

With the context visible at use, each nonempty output fibre supplies one distinguishable action. Two actions in the same fibre are indistinguishable. Thus the one-use zero-error menu has size $d=|\operatorname{im} f|$. The channel with the context as side information also has capacity $\log_2 d$, attained by choosing one button from each fibre uniformly. For fixed probe actions independent of $C$, every single button has a uniform marginal output. With the context always hidden from both decision maker and decoder, all action rows are identical and the zero-error menu has size 1. This is a change in the information available at use. It leaves the preview hardware untouched.

For $q=2$ the variable room copies or inverts a coin according to the chosen button. The constant room copies it with either button. The coin is fresh at final use. The preview holds a separate context fixed. Multiplicities $m=(m_1,\ldots,m_d)$ sum to $q$. A common permutation of lamp names, or any relabelling of buttons, leaves the ensemble laws below unchanged. The maps enter the hardware through contacts. Neither a real number describing a capacity nor a requested direction of preference is passed as input.

## 2. A first-passage result without a comparison gate

**Exploratory extension after the screen.** A particle starts at a single hub. Each button of each room gives one undirected unit wire to its lamp. Parallel wires are allowed. Lamp identities are local to the room. Every lamp, even an unused one, has one wire of weight $\lambda>0$ to its room's exit. The particle takes an incident edge with probability proportional to weight. Whichever exit it visits first determines the room. The two sides have equal total numbers of lamps, button wires and exit wires. The particle has no memory or representation of the future. The built-in asymmetry is that exit wires are attached once per lamp, while approach wires are attached once per button.

For a lamp with $m$ incoming wires, one excursion from the hub reaches that lamp with probability $m/(2q)$ and exits with conditional probability $\lambda/(m+\lambda)$. Otherwise the particle is back at the hub. Write

$$
W_\lambda(P)=\sum_{m\in P}\frac{m}{m+\lambda},\qquad
\Pr(A)=\frac{W_\lambda(A)}{W_\lambda(A)+W_\lambda(B)},\qquad
\mathbb E T=\frac{4q}{\lambda(W_\lambda(A)+W_\lambda(B))}.
$$

These follow by summing a geometric series. $T$ counts single edge traversals and is always even. Introducing a probability of waiting at each step preserves the hitting law and removes the fixed parity of time. For equal button numbers, finite $\lambda$ can distinguish two partitions of equal size. For example $(4,4)$ beats $(6,2)$ with probability $21/41$ at unit weight. As $\lambda$ decreases to zero the probability tends to $d_A/(d_A+d_B)$ and expected time diverges. At zero itself the exits are unreachable.

### Theorem 1 · Sharp uniform scale

For every integer $q\ge2$ and $0<\lambda\le4/q$, the larger of any two unequal menus is reached with probability strictly above one half. For any constant $c>4$, some size and pair fail at $\lambda=c/q$.

**Proof.** It suffices to separate adjacent sizes $x+1$ and $x$, where $1\le x<q$. The function $h(m)=m/(m+\lambda)$ has decreasing increments. The smallest sum at size $x+1$ puts all spare multiplicity on one lamp, giving $(q-x,1,\dots,1)$. The largest at size $x$ balances the entries as evenly as possible. By concavity it is at most $xq/(q+x\lambda)$. Writing $M=q-x$ gives

$$
W_A-W_B \ \ge\ \frac{M}{M+\lambda}+\frac{x}{1+\lambda}-\frac{xq}{q+x\lambda}
=\frac{M[q+\lambda(q+x-xM)]}{(M+\lambda)(1+\lambda)(q+x\lambda)}.
$$

Since $xM\le q^2/4$, we have $q-\lambda xM\ge0$ and the remaining $\lambda(q+x)$ is positive. For sharpness take $q=2x$, $A=(x,1,\dots,1)$ with $x$ ones and $B=(2,\dots,2)$ with $x$ twos. The bound is attained. Its sign equals the sign of $2-(x-3)\lambda$. At $\lambda=c/(2x)$ this is negative whenever $x>3c/(c-4)$. This proves the uniform claim. It does not assert an optimal cutoff for each individual $q$. ∎

At unit weight the first tie occurs at $q=10$ and the first inversion at $q=11$ by the same extremal construction and direct checks for smaller sizes. For $(7,1,1,1,1)$ versus $(3,3,3,2)$ the probabilities of choosing A are $69/139$ at 1 and $6253/11923$ at $4/11$. At $q=17$, $(10,1,1,1,1,1,1,1)$ loses to $(3,3,3,3,3,2)$ at 1 with $P(A)=582/1165$, even though both menu sizes are even.

**Ablation.** If the terminal conductance of each accessible lamp is proportional to its multiplicity, say $m\lambda$, the conditional exit probability becomes $\lambda/(1+\lambda)$ at every visited lamp. The preference disappears exactly. This identifies the role of the wiring. The common value $4/q$ also requires scale calibration. There is no selection of that scale inside the system.

[Exact pairs](results/walk.csv) · [Extrema through 64](results/walk_bounds.csv) · [Independent boundary equations](verify.py) · [Seeded trajectories](results/trials.csv)

## 3. A stricter test on the planned two-copy device

The V arm visits every button once in a uniformly random order. H repeats the first button $q$ times. Each arm has a head bit and one bit per lamp. All bits initially fair and mutually independent within an arm. Starts are either identical copies or independent across arms. A deterministic table $F$ maps the current head and the addressed lamp bit to their two replacements. A common gate with values $g_{ij}\in[0,1]$ emits with that probability on final heads $(V,H)=(i,j)$. The two rooms run independently. A single emitter wins. Matched emissions are ties. We retain them and use a fair coin only for the forced choice. Consequently

$$
P(A\ {\rm only})=p_A(1-p_B),\quad P(B\ {\rm only})=p_B(1-p_A),\quad P(A\ {\rm forced})=(1+p_A-p_B)/2.
$$

A shared replay sends the same V lamp sequence to both arms regardless of their commands. The **strong test** requires a common strictly increasing emission curve in $d$ across all $q$, equality on all partitions of a given $d$, and the $d=1$ emission rate on every shared replay. A decreasing version reverses the order. The weaker screen only separates all different sizes at each fixed $q$. Its results through 9 are finite.

### Theorem 2 · Classification of the strong test

Under these assumptions, the strong test through $q=4$ implies it for every $q\ge2$, even for real-valued gate probabilities. The necessity step uses exhaustive exact arithmetic on the 256 local tables. The sufficiency step below is analytic. The restriction to binary head and lamp states is essential to the scope.

Write $L_d=(1-2^{1-d})/4$. For an absorbing or resetting bit $b$ let $z=g_{b,1-b}$ and $y=g_{1-b,b}$. In all surviving cases $g_{00}=g_{11}=a$. Increase requires $z>a$. Replace this with $z<a$ for decrease.

| Local table | Initialisation | Extra constraint | Emission rate |
|---|---|---|---|
| 32 latches | copied | $y$ free | $a+(z-a)L_d$ |
| 32 latches | independent | $z+y=2a$ | $a+(z-a)L_d$ |
| 4 reset and toggle tables | copied | $z-a=-3(y-a)$ | $a+(z-a)L_d/3$ |

**Finite necessity.** For each table `certificate.py` enumerates every distinct permutation of multiset labels for all partitions at sizes 2, 3 and 4. Each permutation has the same number of underlying action orders. It literally forms all pairs of seeds for independent starts. Each case gives live and replay probability vectors of the four possible final heads. Choose a representative live vector $R_d$ for each size. Stack the rows $P_{\rm live}-R_d$ and $P_{\rm replay}-R_1$ into $E$. Gate vectors satisfy $Eg=0$. If any $R_{d+1}-R_d$ is in the row span, strict order is impossible. Integer elimination after clearing denominators rejects 220 tables for copied starts and 224 for independent starts. For each survivor, the program compares both row spaces for equality with the displayed constraints, checks the slope on representatives by another row-span test, and checks the actual transition table against the two families. No numerical rank threshold or inference from a long run is used.

**Latches.** For a trigger lamp bit $t$, an existing $b$ head remains $b$ on either lamp. A $1-b$ head switches to $b$ on $t$. On the remaining input the pair stays unchanged. There are two choices each of $b,t$ and three free lamp output bits, giving 32 maps. On copied starts H triggering implies V triggering. Only the off-diagonal $(b,1-b)$ can occur. Its probability is $1/2$ for the initial nonabsorbing head times $1/2$ for a neutral first lamp times $1-2^{1-d}$ for another lamp triggering. Shared replay stays diagonal. For independent starts the marginal probabilities of firing are $1-2^{-d-1}$ and $3/4$. The balanced gate cancels the joint term, yielding the same formula. The two replay marginals coincide.

**Reset and toggle.** These four tables leave every lamp fixed. A trigger resets the head to $b$, a neutral lamp flips it. This secondary class genuinely uses parity. Put $U=1[V\ne b]$, $D=1[H\ne b]$. Then $\mathbb E D=1/4$. The needed contrast before dividing by three is

$$
\mathbb E[3(1-U)D-U(1-D)] = 3/4-\mathbb E[U+2UD].
$$

Conditional on $k<q$ neutral contacts, the binary word of contacts is uniform. $U$ is the parity of the terminal run of neutral contacts. On words starting neutral, $D$ is fair over the initial head and $U$ is fixed. Thus the conditional expectation of $U+2UD$ is the probability of an odd suffix plus the probability of an odd suffix starting from a word whose first contact is neutral. Rotating that first neutral contact to the end maps the latter words bijectively to words with a positive even suffix. The sum is $k/q$. If all contacts are neutral, $U=D$ is fair and the expectation is $3/2$ instead of 1. This exceptional event has probability $2^{-d}$ and $\mathbb E[k/q]=1/2$. Substitution gives $L_d$. Copied replay again stays diagonal. ∎

A deterministic increasing latch with copied starts requires $a=0,z=1$. Either value of $y$ works. Thus there are 64 successes, including 32 single-pattern gates. With independent starts no binary gate works. Allowing the values $0,1/2,1$ gives 288 increasing examples with copied starts and 32 with independent starts. The toggle constraint cannot increase on either of those gate grids. Gate complementation reverses the sign exactly, so uniform counting does not select a direction. Counting is conditional on the encoding.

In the integer representation, inputs and outputs use $2h+\ell$, and the low two bits of a rule encode the first output. Gate bit $2V+H$ encodes one emitted bit. The planned example 236/4 is OR with unchanged lamps and emission on $(1,0)$. The seeded draw **within the successful set** gave 167/6. Gate 6 is XOR. Replacing it by gate 4 preserves the live and copied replay curves for this table, since $(0,1)$ is unreachable there. These versions can be distinguished under a change of protocol.

## 4. Controls that constrain the interpretation

### Matching the visible statistics

The collision probability of two independent uniform buttons in a fixed context is $\sum_i m_i^2/q^2$. The entropy of the lamp under uniform actions in that context is $\log_2 q-q^{-1}\log_2\prod_i m_i^{m_i}$. Both comparisons reduce to integer arithmetic. The first matched pair with different $d$ of equal parity occurs at $q=27$ among all partitions through that size. The two statistics agree exactly, including collision probability $13/81$. In the table, a superscript in a partition denotes repetitions.

| $q$ | A | B | $d_A,d_B$ | OR / gate 4 | Walk at 1 |
|---|---|---|---|---|---|
| 2 | $1^2$ | 2 | 2, 1 | 9/16 | 3/5 |
| 9 | $4,1^5$ | $3,2^3$ | 6, 4 | 131/256 | 6/11 |
| 27 | $6^3,1^9$ | $9,2^9$ | 12, 10 | 8195/16384 | 165/326 |
| 54 | $12^3,2^9$ | $18,4^9$ | 12, 10 | 8195/16384 | 1805/3482 |
| 72 | $18,12^3,2^9$ | $18^2,4^9$ | 13, 11 | 16387/32768 | 125/242 |

The 9-button pair matches collisions only. The last two pairs have only even multiplicities. At 72 the maximum multiplicity also agrees. The full multiplicity histograms necessarily differ. The exact OR effect at 27 is only 0.01831 percentage points above chance. No finite amount of matching rules out every Boolean property one could construct after the fact. The two explicit mechanisms require no cycle-length test.

### Replay, identifiable control and chronology

* **Same tape.** With both ports reading the same sequence, copied OR heads coincide. A readout of V alone retains a false preference. Swapping the real maps before the preview reverses the live response. Hiding the final context or swapping the future actuator after all observations leaves the original response unchanged.
* **Two different tapes.** A scheduled playback on each physical port can reproduce the live joint law exactly when V always uses port 1. Randomly route the two commands to the two ports and undo this permutation before readout. A fixed recording cannot follow it. On two buttons, XOR still gives $9/16$ for both live and recorded devices. Gate 4 falls from $9/16$ to $17/32$ under this replay. The balanced gate $g=(1+V-H)/2$ gives $17/32$ live and $1/2$ on the two recordings. This case uses copied starts. The tapes are fixed independently of the routing coin. An adaptive simulator that sees the coin would require another test.
* **Information bound.** With equal priors on two future wirings that reverse the correct answer and the same distribution of every pre-choice observation, any randomized policy on those observations has mean accuracy exactly $1/2$. Condition on the history and its random coins. The output is fixed and is correct in one of the two worlds. The hidden swap is a limit on inference. Failure there alone cannot diagnose the presence or absence of a goal.
* **Renewed offset.** At two buttons, keep the first contact common, then draw independent new uniform offsets per port. With copied OR starts, the initial head must be zero, the first lamp neutral, the other lamp marked, and the final two addresses respectively new and old. This gives $1/32$ emission for either room. This row uses unobserved, renewed offsets at use as well.
* **Mixture.** Suppose a menu is sampled before preview. A always gives 2 options. B gives 1 with probability $2/3$ and 9 otherwise, all on 9 buttons. Mean size and mean log size both favour B. Yet the OR device picks A with probability $1067/2048$ over these trials. This is a nonlinear response averaged over realised menus. The device was never asked to choose a lottery before seeing its draw.
* **Incomplete interrogation.** Replace the V sweep with $t$ uniform draws with replacement. H repeats the first. Let $U$ be the fraction of buttons with a neutral lamp in a random marking. Then $p=1/4-\mathbb E[U^t]/2$. The term is computed by counting subset sums of the multiplicities. At 27 buttons the first three draw budgets tie, 12 draws give $P(A)\simeq0.498954$, and 64 draws give $0.500131$. Even the sign can depend on sampling.

### Substituting a random actuator

This exploratory test separates the **intended command** from the **button actually pressed**. For the two-button rooms, a fair independent actuator can replace the command at final use. The coin remains visible. Uniform intentions still give the same conditional lamp marginals within each room. Yet the channel from intent to lamp has identical rows within each room, so both zero-error menus from the agent's point of view have size 1. No announcement-reading mechanism is assumed.

| Who presses at final use | What the preview interrogates | Gate 4 | Balanced gate |
|---|---|---|---|
| Agent | Live buttons | 9/16 | 17/32 |
| Random actuator | Live buttons | 9/16 | 17/32 |
| Random actuator | Shared random press stream | 1/2 | 1/2 |
| Random actuator | Separate random press streams | 67/128 | 1/2 |

The numbers are forced A probabilities. With two separate random streams in A, the shared head must start at zero and the two marks must differ. Given these events, V sees a mark with probability $3/4$ and H misses both with probability $1/4$. The false emission rate is $3/64$. B cannot give an off-diagonal pair. The balanced gate cancels this artefact by symmetry of the two marginals. See [the eight exact rows](results/actuator.csv). Using advance information about the future actuator is a distinct, untested task.

### Persistence

For an exploratory variant, freeze the marks on the $q$ lamps. At every visit rewire using a fresh full uniform permutation shared by both arms, replacing the cyclic offset. Between visits, each OR head persists with probability $\rho$ and is otherwise replaced by an independent fair bit. Gate $(1+V-H)/2$ uses the realised terminal heads. With $m$ marked lamps, let $u_k=\binom{q-m}{k}/\binom qk$. For $k$ distinct contacts the untriggered probability evolves as $r'=u_k(\rho r+(1-\rho)/2)$. The stationary firing probability for $\rho<1$ is

$$
s_k=1-\frac{(1-\rho)u_k}{2(1-\rho u_k)}.
$$

Against a one-option room the choice probability is $1/2+(s_d-s_1)/4$. With 6 lamps, 3 marked, $d=6$, $\rho=1/2$, this gives $13/24$. A single run gave 108,348 choices of A in 200,000 visits after 300 warm-up visits. These visits are correlated. The CSV also averages over different frozen fields. With no relaxation, every head eventually latches for $m>0$. With no marked lamps, initial equal heads stay equal. For copied fair starts, the probability of V alone firing at visit $t$ is $(u_1^t-u_d^t)/2$ conditional on the field. Thus the original one-sided gate loses its effect too. Renewal is an explicit environmental assumption.

## 5. Noisy panels and the original question from study 15

In the two regular six-button panels of study 15 every lamp has equal incoming multiplicity. Represent both supported outcomes as wires. The walk ties. If the V arm sees every lamp and H sees the two lamps of the first button, copied OR emits with probability $(2^{-2}-2^{-6})/2=15/128$ on either panel. The conditional deterministic experiment has changed the model. The successful mechanisms do not solve the original noisy problem.

**Exploratory third mechanism.** In a cyclic menu of $n$ buttons, button $i$ has three equiprobable outputs $i+\{0,s,t\}$ modulo $n$. Keep six distinct nonzero oriented differences and $\gcd(n,s,t)=1$. This gives connected, degree-six conflict graphs. All rows have entropy $\log_2 3$, uniform actions give uniform outcomes and Shannon capacity is $\log_2(n/3)$. Yet the maximum number $M$ of pairwise disjoint supports can differ. This is the one-use zero-error criterion.

Pick a uniform feasible button, occupy its lamps, and repeat until no further button is feasible. A single uniform lamp emits if occupied. If the random maximal packing has size $K$, the emission rate is $3\mathbb E K/n$. Recursing over the next feasible button gives the entire exact law. Separately, count all independent subsets by size using deletion or inclusion of a fixed button. The maximum size is the degree of the resulting polynomial $Z$. Across $7\le n\le31$ we kept 96 difference sets up to multiplication by a unit. This equivalence need not capture all graph isomorphisms. The 212 within-size pairs share panels and are not independent samples.

| Pair subset | Count | Larger $M$ wins | Smaller $M$ wins |
|---|---:|---:|---:|
| Unequal $M$ | 143 | 130 | 13 |
| Unequal, parity matched | 41 | 38 | 3 |

Of 69 equal-$M$ pairs, 68 also show unequal choices. At 15 buttons the supports based on 015 give $M=5$ and $\mathbb E K=19/5$. Those based on 014 give $M=4$ and $\mathbb E K=47/12$. The first room wins with probability $293/600<1/2$. At 27, the same base triples give 9 versus 7 and another inversion, with $P(A)=4873969191593/9807557760000$.

**A residence alternative.** With probability one half propose switching rooms, allowed only on the empty set. Otherwise update one uniform button. Activate it with probability $\lambda/(1+\lambda)$ when unblocked and clear it otherwise. This parameter is a separate activity, unrelated to the walk. Within-room transitions between feasible sets differing by one element have ratio $\lambda$. Empty-set transfers have ratio one. Detailed balance gives stationary mass proportional to $\lambda^{|S|}$, so room A has time share $Z_A/(Z_A+Z_B)$. Stationary transfers in each direction remain equal. For 015 versus 014 at 15 buttons, $Z_A-Z_B=\lambda^3(3\lambda^2-5)$. The time-share preference flips at $\sqrt{5/3}$. Conflating dwell time with choosing a door would misidentify this effect.

## 6. Interpretation and prior work

The walk exhibits a directional effect without a comparator, the latch passes stronger equalities using two prescribed interventions, and random packing handles some noisy panels. Their failure modes expose the role of conductance, novelty and occupancy. A device can be consistent with a preference over menus even when its state is exhausted by these variables. Nothing here demonstrates a learned general value, subjective experience or spontaneous goal formation. A useful next test would vary a **visible and usable** pre-choice cue for a later change in control, while matching the preview. Require transfer of the cue's effect after reversing the relation, with matched memory and no externally selected positive gate.

* [Klyubin, Polani & Nehaniv (2008)](https://doi.org/10.1371/journal.pone.0004018) discuss empowerment and contextual channels. Our menu, Shannon capacity and observable choices are separate quantities.
* [Doyle & Snell, Random Walks and Electric Networks](https://arxiv.org/abs/math/0001057) give the background for first-passage probabilities. The scale bound above follows directly from the specified parallel wires.
* [Greedy maximal independent sets via local limits](https://arxiv.org/abs/1907.07216) provides context for random greedy packing.
* [Devine et al. (2024)](https://doi.org/10.1016/j.cognition.2024.105742) study intrinsic and instrumental explanations in human choice. This project has no human participants.

The general mechanisms have established precedents. No priority claim or external validation is implied. The analytical and code cross-checks in this release are internal.
