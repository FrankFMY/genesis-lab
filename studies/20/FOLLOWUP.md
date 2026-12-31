# Follow-up · Can an agent learn where to consult a backup?

This is a second, exploratory design log. After running the 13 conditions in [actor.cpp](actor.cpp), we saw 65.354% late allocation to K against R, 66.657% to K against S, and no effect of denying the outside forecaster its use of X when the actor's own writes were unchanged. This log fixes the next test before running it.

## Ordinary observations can be insufficient

The body now stores an early hint for delayed use. The actor reads its *retrieved* hint together with the retained context and future target when forming traces. In a memory failure, the working copy is replaced by a fresh bit before use. In an independent world, the working copy is intact but the future target is a fresh bit. On ordinary reads, accessible triples in both cases are uniform. A copy of the input is kept in a second register, initially inaccessible. No sign or flag tells the actor whether it forgot anything.

Use two ports, each with a working and a backup route. Choose one of the four freely each round, using the same two-record pulse mechanism, each route with a separate trace. The external source receives no action and does not change in response. The actor has no comparator of the two copies. The only possible data are one retrieved bit, the free context, and the later target. The observer separately holds the truth labels.

Use seed 13 for 512 independent starts. Each of five blocks lasts 4,096 rounds. Begin with backup reads silently returning the working copy. Enable actual backups. Exchange which port is recoverable. Disable backups without clearing the traces. Then restore access with the original roles. Only the recoverable port with backup enabled can supply a predictive triple. Report how often that particular route wins against a baseline of 1/4, how often the corresponding port wins, subsequent prediction accuracy, and the transient after closure. Score the last half of each block. In a separate arm give access to a backup on every request but no choice of route, preserving the choice of port. Couple the blocked histories of two opposite assignments exactly.

## Holding the world fixed

Both ports now have perfectly diagnostic original hints. One of the two working memories corrupts its hint at retrieval. Exchange that impairment and return without changing the external mechanism. Compare learning from retrieved signals against learning from original signals with the same downstream impairment. In both versions the forecast uses the actual retrieved hint. A third, observer-only knockout makes the forecaster blind after both traces have been written from the same retrieved data. Check whether the decisions remain identical there. Use seed 14 for the matched external schedules.

## Checks and boundaries

Use the later seeds for numerical replication, stress tests and any new explorations. Derive a finite diagnostic limit for a hidden fair sign. Derive the stationary rule for the trace-driven sampling chain separately. Do not equate late average allocation with one-shot classification. Explicitly test selective rewiring, variation in base rates and a dependency that requires more retained context. Any further analyses outside these logs are exploratory.
