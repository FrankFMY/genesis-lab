# When does a controller check its own control?

**Genesis 18.0 · Technical note · 31 December 2026**

[Main protocol](https://github.com/FrankFMY/genesis-lab/blob/bcc6679a8da4b58c409e66241a0428d205e4d886/studies/18/PLAN.md) · [Follow-up design](https://github.com/FrankFMY/genesis-lab/blob/4c8c38b9d96a3bed72addd47d72d7b556108db3e/studies/18/FOLLOWUP.md) · [Reproduction](README.md) · [Data](results/)

**Claim.** An unscored local habit process can settle into an intervention policy whose stopping time depends on the reply and whose decision controls its next motor output. In the fixed follow-up 9 of 200 million lives consolidated every required instruction in a binary task. A separate calculation predicted 8.606. Neutral fixation of behaviour explains the result. The process neither discovers a general scientific method nor supplies evidence of a felt desire.

**Scope.** The original protocol covers the two-polarity problem, the circuit census and history tests. The faithful-link world, average-probe comparison, composition, shared polarity model and habit process are exploratory. We specified the large direct follow-up after the conditional estimate and before running that sample. No person, organism or trained language model participates as a subject.

## 1 · What is at stake

At a probe, X is a visible independent fair bit. The controller chooses a colour c and a motor command U. One tick later its motor emits Y. The alternative to a probe is to park and select a route R. A hidden fair bit H stays fixed within an episode. With a fixed polarity $b_c$,

$$
Y=b_c\oplus\begin{cases}U&H=1,\\X&H=0.\end{cases}
\qquad d=U\oplus X,\quad r=Y\oplus X=b_c\oplus Hd .
$$

Thus d is a decision to follow or oppose the cue. A change of d is not necessarily a change of U. A separate fresh private motor signal V, sent after parking, reaches the next output exactly when $R=H$. Otherwise the output is a fresh external coin. Intervene on V holding that coin fixed. This is a real difference in the finite transition law. Both outputs are marginally fair. The route has no further effect on acquisition. The role of the motor, the route convention and the availability of parking are supplied. There is no feedback from a success bit, loss, curiosity bonus, cost, selection or survival.

**Three tests.** In free play start blank, require a probe, then identify the wire, park at first certainty and choose the working path in every allowed world. In the history test clone the machine after any consistent prefix before first certainty. Either direction can be externally imposed, including arbitrarily many redundant repeats. At nonempty unresolved prefixes demand a probe that resolves H on the next tick, whenever one exists. At first certainty demand immediate parking on path H. Both values of the visible bit must work. Once parked, additional evidence is outside the test. Transfer changes the available contexts or physical law. A single correct guess in a single world is insufficient.

The original world assigns independent fair polarities for either H. One direction within a colour always leaves H unresolved. Both directions in that colour identify H as $r_0\oplus r_1$. With no paired colour, either H can explain the entire history by assigning suitable polarities. These statements also hold for histories chosen adaptively, since the decision rule cannot see H given its observations.

### A clock exposes a weakness

In the original noiseless task a fixed schedule can choose the same colour twice in opposite directions and return the exclusive OR of the replies. It succeeds on every free run. For two imposed probes sampled uniformly over colours and directions it stops prematurely with probability $1-1/(2n)$ for n colours. An agent remembering just the two directions still stops prematurely with probability $(n-1)/(2n)$. These are unconditional fractions. See [transfer](results/transfer.csv).

A one-colour adaptation of the [Genesis 17 mechanism](https://github.com/FrankFMY/genesis-lab/blob/6ee73cc17ce49354d7fbbd8dab6935916d0d81ad/studies/17/REVIEW.md) stores r separately by direction. Until the first different direction, all records in the chosen bank are identical. Its repetition probability after t commands is $1/2+g\min(t,4)^2/128$ for gain product $g$. Tied signs give a chance of identification by probe four of about 84.61%, below independent choices at 87.5%. Reversing one sign gives 90.09%. Neither update offers a stop. See [timing](results/timing.csv).

## 2 · Two writable cells and an exact census

Each of two cells is blank or contains a bit. The state index is $q=l+3r'$ where a ternary digit is zero when blank and one plus the stored bit otherwise. Each of the nine states has one of six equally likely instructions. Codes 0–1 follow, 2–3 oppose and 4–5 park. The low bit selects the route on parking and otherwise has no motor effect. A command writes a bit $w(X,U,Y)$ to address $g(X,U)$, overwriting that cell. Count all 16 binary addresses and all 256 binary writes. All table entries are drawn once independently. Relative cells are the particular encoder $g=d,w=r$. Even the raw-encoder family has a motor interface that can follow or oppose the cue. It is not a uniform prior over machines in general.

**Encoder constraint.** On the strict test, for fixed d the two replies require distinguishable singleton states. In the independent world a common opposite reply can demand opposite routes. In the faithful world below one first reply parks while the other continues. For any fixed X the write address is independent of Y, so these two replies exhaust both marks at that address. The two directions cannot use the same address. In the independent world their next commands differ. In the faithful world at least three different outputs are needed on the combined singleton states. Thus the address must encode d up to inversion. For each d the write must encode r up to a direction-specific inversion, independently of X. Exactly $2\cdot2^2=8$ encoders qualify. All eight are equivalent by cell and symbol relabelling.

| One colour | Original, free | Original, history | Faithful, free | Faithful, history |
|---|---:|---:|---:|---:|
| Instructions per compatible encoder | 576 | 64 | 10,368 | 96 |
| Across all raw encoders | 4,608 | 512 | 82,944 | 768 |
| Inverse fraction of 41,278,242,816 | 8,957,952 | 80,621,568 | 497,664 | 53,747,712 |

The free counts use direct enumeration, including all encoders outside the strict set. In a relative bank, four initial codes can start. For the original history test, four singleton states each have two acceptable codes and four resolved states must park correctly. This gives $4\cdot2^4=64$. In the faithful case two singletons continue, two park, three pairs park and one pair is unreachable. This gives $4\cdot2^2\cdot6=96$. Restricting to free play leaves unvisited entries unconstrained. [Python](cells.py) intersects admissible outputs, [C++](enumerate.cpp) scans 80,621,568 encoder and instruction combinations and counts all completions of the route bits. [All 1,280 passing records](results/circuits.csv) are replayed from raw inputs.

**Unselected population.** A route bit unused by the controller before parking has mean success one half conditional on any stopped motor history when sampled independently. For a fixed world each of the four physical (X,U) pairs uses one address and one write value, so there are $4^4$ equiprobable effective maps. [paths.cpp](paths.cpp) propagates their exact counts across all $3^9$ motor tables, grouping signed cell permutations. After 32 probes or earlier parking, 27.7778% of raw controllers have encountered an identifying pair, 11.5292% have also parked, and half of those route correctly on average. This last number describes one life, unlike the tests over all worlds. The separate five million free trials include the two cell populations, general seven-state tables, fresh random choices and the two-step clock. The largest marginal discrepancy over the two populations with exact paths was 1.779 standard errors rounded up. Repeated time points are dependent.

## 3 · Why the reply can matter

In the **faithful** variant a live wire has $b=0$. A passive wire still has a fair fixed polarity. A mismatch $Y\ne U$ proves the wire passive. On agreement either explanation remains possible. Choosing the other direction in the same colour resolves it. Every passing history controller therefore checks once in one quarter of episodes and twice in three quarters. The check is useful even though the agent receives no reward. This is an outcome-dependent response. A reflex comparing two bits can implement it.

### Theorem 1 · An exact comparison at equal mean probe count

Let a live wire instead have an inverted polarity with probability $\alpha\in[0,1/2]$, fixed over the episode. Retain the faithful controller unchanged. In a single colour, its mean number T of probes and probability A of transmitting V are

$$
T=(7-2\alpha)/4,\qquad A=1-\alpha/2.
$$

The best strategy selecting the number of probes before the replies, allowed to randomize and to use all replies to choose its route, achieves $1/2+T/4$ at this same mean. The difference is $(1-6\alpha)/16$. **The threshold is 1/6 for this fixed-polarity perturbation.** This is not a threshold for independent bit errors.

**Proof.** The mismatch probability is $1/4+\alpha/2$. Every error of the retained controller occurs on a live inversion. With zero probes the optimum is 1/2. With one probe, maximization in the separate match and mismatch branches gives $3/4-\alpha/2$. Any schedule with at least two probes achieves at most one. These points lie on or below the line $1/2+t/4$. A mixture of zero probes and a complementary pair attains the line for any mean between zero and two. For $\alpha=0$ a mixture of one and two also suffices.

There are only two first-reply branches. If continuing, taking the other direction at once weakly dominates any more expensive alternative, as it identifies H exactly. Stopping just on agreement instead of mismatch has savings $(3-2\alpha)/4$ against two probes and sacrifices 1/4 success, placing it below the line. Thus the upper boundary for adaptive strategies is the concave envelope of the two endpoints and the retained policy. For $\alpha\ge1/6$ the entire envelope agrees with the schedule bound. At $\alpha=0$ the maximum is already attained at 7/4 and stays one. Random cues independent of the hidden parameters supply only randomization in these coordinates.

[budget.py](budget.py) evaluates $2+2(2+2\cdot2^2)^2=202$ deterministic trees through depth two at 28 parameter values. The finite sweep checks a proof valid on the interval. A separate [independent-noise test](results/noisy_stop.csv) flips each emitted bit afresh. With a 5% flip rate and no polarity error the same rule succeeds in 92.75%. For any independent flip probability strictly between zero and one, every finite response string has positive likelihood under both H. Absolute certainty from finite probes disappears.

## 4 · Can a blank table grow this policy?

This is the central developmental extension. Use the faithful world and **relative** cells. Clear both cells on each new episode and resample H and its allowed polarity. Across episodes retain the following plastic mechanism. Initially no state has a chosen action. On visiting an unfrozen state draw one of the six codes independently and uniformly. If it equals the last code drawn at that state, keep it permanently. Otherwise remember the new code. No signal about control or performance enters consolidation. Two codes with identical motor commands but different latent route bits count as different. A parked agent waits until the next reset. Unfinished episodes reset at an externally fixed age. The agent has no countdown.

Require actual fixation of every necessary instruction. For a strict pass this includes all eight reachable states, with the opposite initial direction potentially imposed at evaluation. Repeating a forced direction with the same physical settings overwrites its cell with the same bit. The free pass requires fixation only on the controller's own trajectories in all three worlds. A lucky unfrozen action never counts.

### Proposition 2 · Deferred decisions separate learning from luck

Give each state its own infinite iid sequence of codes. Its eventual first repeated code exists almost surely and is uniform by relabelling. The nine eventual codes are independent before exposure. The agent reveals prefixes of those sequences adaptively. Thus the probability of a completely compatible latent table is $96/6^9=1/104976$. The probability for just its own paths is $10368/6^9=1/972$. These are upper bounds for the corresponding fixed outcomes at finite ages.

For the free criterion the bound is attained in the infinite-episode limit for resets allowing at least three decisions. The initial instruction freezes almost surely. If its eventual table is compatible, all worlds of positive probability recur, so the required singletons and then the required pairs receive infinitely many visits until frozen. Conversely any frozen free success agrees with the latent table on its entire free domain. For the strict criterion the opposite first direction becomes inaccessible after initial fixation. Compatible entries that have never been consolidated cannot count. This is a mechanism by which spontaneous specialization can obstruct transfer.

A direct positive-probability witness in [certificate.py](certificate.py) uses 14 possible episodes with appropriate draws. It is an existence argument, deliberately constructed. The table in the experiment was never initialized from this witness.

### Results and audit trail

| Setting | Lives | Frozen free passes | Frozen history passes |
|---|---:|---:|---:|
| Eight ticks, exploratory | 1,000,000 | 1,007 | 0 |
| Three ticks | 1,000,000 | 1,074 | 0 |
| Sixteen ticks | 1,000,000 | 1,089 | 0 |
| Eight ticks, direct follow-up | 200,000,000 | Not scored | 9 |

**Conditional calculation.** Because a strict success implies a compatible latent table, factor the probability into $1/104976$ times the chance of visiting and freezing all necessary states given that compatibility. [conditioned.cpp](conditioned.cpp) samples each required final code uniformly from its allowed set. Generate an ordinary sequence to the first repeat, then exchange the repeated symbol with the target symbol throughout the sequence. By permutation symmetry this is the conditional law given that target. The order of visits still comes from the actual decisions. Across a million conditional histories, 4,517 finished by episode 512. The estimate for the original process is $4517/(10^6\cdot104976)$, predicting 8.606 in the direct study. A paired intervention forcing a fair first direction after the initial instruction was emitted gave 1,000,000 completions within this **conditioned** sample. It cannot be counted as spontaneous performance.

**Direct sample.** [direct.cpp](direct.cpp) starts 200 million new lives with ordinary independent draws from a separate generator. A life can be rejected early only upon an incompatible frozen code or when freezing the first direction makes a still-required singleton unreachable. Neither condition can be reversed. Rejected starts stay in the denominator. The program logged 135,767,518 incompatible, 64,232,437 inaccessible at initial fixation, 36 unresolved at the horizon and 9 successes. The observed incidence is 4.5 per 100 million. A two-sided 95% equal-tail binomial interval obtained by [inverting the tails](statistics18.py) is approximately 2.06 to 8.54 per 100 million under the independent-life model. This quantifies simulation uncertainty only.

[shadow.cpp](shadow.cpp) follows the same random draws with a different representation of memory and the decision tests. It agrees on the IDs and episode numbers of all successes. For each of the 36 unfinished cases, permit any command at every remaining unfrozen state and compute every reachable address in every allowed world. Even this enlargement cannot visit the missing address. There were 18 cases of each missing diagonal pair. The original classification as unfinished at the horizon is retained. [audit_lives.py](audit_lives.py) replays all 1,054 recorded events and traverses the joint graph of memory and still possible worlds. The nine successful lives fixed all required codes between episodes 22 and 64. These are internal checks on one sample.

**Interpretation.** A stable answer-sensitive policy emerged during individual histories. No systematic improvement over the distribution of random completed tables was demonstrated. A law that retains accidental repetitions explains both the successes and their scarcity. The memory addressing, input representation, availability of stop, local consolidation rule and resets were all supplied. In particular these nine lives did not have to discover how to address the two cells. The direct rate must never be compared as if it were the same event as the raw-encoder census.

## 5 · Memory under forced histories

### Theorem 3 · State requirements

Count the states of a deterministic controller whose current state determines the action and final path. The current cue can be supplied separately. An observed record can be forced at any unresolved prefix. Stop states count as states. For n positive colours the minimum is

| World | Free, original task | All consistent prefixes |
|---|---:|---:|
| Independent polarity for each colour under both H | 5 | $5^n+2$ |
| Live wire never inverted | — | $3^n+2$ |
| Live wire has one unknown polarity shared by all colours | — | $2\cdot3^n+1$ |

**Original.** Each colour is either empty or has exactly one observed direction with one of two replies. All $5^n$ combinations can occur while unresolved. Two different summaries are distinguishable by one additional record in a differing colour. Against an empty cell, complement the observed direction. Against a different direction, repeat one and complement the other. Against a different reply to the same direction, take the opposite direction and the same new reply in both histories. This demands opposite final routes. The extensions can be chosen consistent with both histories. Neither terminal state can merge with an unresolved state or the other terminal. Storing this summary and finishing a comparison at any occupied colour attains the bound. On unforced runs a fixed first probe needs just two states for the two replies and two final states plus the start. Fixing X on the first two steps proves the lower bound since the second direction must differ from the first and both replies matter.

**Faithful.** An unresolved colour is empty or contains one direction d with $r=d$. The same distinguishing arguments apply to differing directions and empty cells. A mismatch parks on zero. A completed matching pair parks on one.

**Shared live sign.** In an unresolved nonempty history the quantity $s=r\oplus d$ has a common value across all records. A disagreement proves passivity and any complementary pair resolves H. Store the common bit and the occupied directions. There are $1+2(3^n-1)$ unresolved possibilities. For equal common bits use the preceding direction tests. For opposite common bits, a common occupied direction can be complemented, giving opposite final answers. Otherwise repeat a direction of the first history with its old reply. In the other history it either completes a pair or contradicts the shared sign on a new colour. The empty history is separated by completing a pair. This proves minimality. [worlds.py](worlds.py) builds candidate-world sets, checks all current-state decisions, and searches for separating continuations through four colours.

### How scarce are minimal uniform machines?

In the original task put $K=5^n+2$, $B=2n+1$, $E=16n5^{n-1}$ and

$$
L=2n\prod_{j=1}^n j^{\binom nj4^j}.
$$

With a fixed start state the fraction of uniform K-state tables passing every history is

$$
\frac{(K-1)!}{4}\left(\frac{L}{B^K K^E}\right)^p .
$$

Here $p=1$ for relative command and response coordinates, $p=2$ for independent current-cue rows with raw U and Y. Each state has a separate independent route bit shared across current cues. Each legal transition is uniform over K destinations. At minimal size all reachable summaries have distinct labels, giving $(K-1)!$ assignments. From an unresolved word with j occupied colours there are $4n-j$ consistent records. Summing gives E. There are $2n$ legal first probes and j resolving actions in a nonempty summary. Each terminal must park with the correct route. Illegal records and unused bits are free. All assignments are disjoint by reachability. [Values](results/minimal_tables.csv) refer to this table prior only.

### Many colours with one repeated local circuit

Copy a successful two-cell local device to each colour with identical instructions. Select the colour with highest fixed random rank of its local memory state, breaking ties by position. Ranks are a random permutation of nine labels. In the original world all four terminal states must outrank every singleton, and the four singletons must outrank blank. These comparisons are necessary already with two colours because each pair can occur at the first resolving record or at an unresolved prefix. They suffice for every number of colours. Exactly $4!4!/9!=1/630$ of rank orders work given a passing local circuit. The faithful world uses five terminal and two questioning states with one unused pair, giving $5!2!/8!=1/168$. [All rank orders](results/orders.csv) were checked. This is a separate architecture with additional memory.

No such uncoupled ranking works for the shared-sign world at two colours. Any singleton alone must lead to a new probe, so two singleton states cannot trigger parking when their signs conflict. A four-state global monitor can override the motor on a sign discrepancy. Start silent, remember the first sign, stay silent on agreement and override to route zero on disagreement. [monitor.csv](results/monitor.csv) counts monitors required to implement exactly this interface. With k input symbols split by sign and three possible outputs, there are $3!/(3^4 4^{3k})$ successful minimal tables since all three nonterminal rows are prescribed. This monitor was engineered after identifying the failure.

## 6 · When a good policy tests the wrong thing

With a hidden bypass replace transmitted U inside the wire by a fresh copy of the upstream intention $X\oplus d$. Leave the controller and all observations unchanged. Intervening on d can still change Y. Toggling the physical U wire downstream while holding that intention fixed never does. Thus even a perfect policy cannot establish which physical link caused the effect from ordinary command histories. An additional downstream intervention is required. The [matched-world checks](results/twins.csv) separately cut the readout and reverse the later routing. For an otherwise correct original rule, fixing R at zero gives 50% and reversing the later routing gives zero, with identical acquisition.

The strong question remains open. Does the system learn *which* interventions matter because they are informative? A useful next test would vary the reliability of the live link between recurring contexts while exposing new downstream interventions. Hold motor opportunities and the observable counts of prior commands fixed. Require within-lifetime transfer to the changed class, with no supplied recoding, trial reward or selection of successful lives.

## Context and limitations

* [Moore (1956)](https://www.cs.cmu.edu/~cdm/resources/Moore1956-gedanken-experiments.pdf) studies experiments that distinguish sequential machines. The history lower bounds here use the same general idea of separating continuations.
* [Wald and Wolfowitz (1948)](https://www.barkerstats.com/PDFs/COVID/%24AllfilesMax/perm_Wald_SPRT_Optimality.pdf) give classical results on sequential tests and sample size. Our calculation concerns a particular binary experiment and externally compared mean costs.
* [Steyvers et al. (2003)](https://doi.org/10.1016/S0364-0213(03)00010-7) study causal learning from observation and intervention. [Schulz and Bonawitz (2007)](https://pubmed.ncbi.nlm.nih.gov/17605535/) and [Cook, Goodman and Schulz (2011)](https://pubmed.ncbi.nlm.nih.gov/21561605/) motivate controls for confounding and the availability of informative actions. These experiments with people do not validate a motivational interpretation of our circuits.
* [Pathak et al. (2017)](https://proceedings.mlr.press/v70/pathak17a.html) use a prediction-based curiosity reward. The local fixation process in this study has no prediction target or reward. Repetition and empirical reinforcement of existing actions remain structural biases.

All mathematical arguments and computations are internal to this project. External review of the history minimality proof, the conditional sampling and the absorbing rejection tests would be valuable. No claim of scientific priority is made.
