# Genesis 21.0 · Is a lesson worth taking before it can be used?

Public design record, 31 December 2026. Written before the first run. This continues [the last question of study 20](https://github.com/FrankFMY/genesis-lab/blob/27ec1d2fa775a3b53a21b1d0478bdc5aa7b53e4c/studies/20/REVIEW.md). The design is informed by that study. This is a project log, with no external registration.

## Primary experiment

A controller requests one of two lessons before any current or future context is visible. A lesson supplies one fresh fair bit X for one side of the apparatus. Predict two current outcomes, wait, then predict **all eight** later outcomes, four for each side. All future predictions are committed before any future target or missing context is released. The current context and targets in the primary experiment are independent of both lessons. No accuracy, rank, error, reward, punishment, viability change or instruction about future usefulness reaches the controller.

For each future slot and side generate a fresh independent fair context Z and a fixed hidden polarity per wire. The eventual outcome is the product of X, Z and that polarity in signs. A working context C is always available. On a timely wire it equals Z. On a late wire it is an independent bit and Z becomes available only after the prediction deadline. No indicator of type is shown. Thus both lessons equally explain their eventual archives. Only the timely lesson helps beforehand. The same bit can be reused for several different questions, so a fourfold increase in scored opportunities is not four independent bits of knowledge.

The policy stores the last 32 selected episodes per side, each with five triples (X,C,Y), one for now and four for later. On each proposal draw a fair side, a uniform slot among all five and two independent record indices with replacement. A complete triple match triggers the request. Otherwise retry internally without collecting external evidence. Missing reads are fresh fair triples. The same match gate treats every time alike. It does not evaluate a forecast. A separate meter predicts all outcomes, including the unselected side, by a majority at available inputs, using fair tie breaks. No target is used before its forecast. Filling a trace, matching, episode boundaries, retention and time alignment are designed. The actor learns the records and their statistics, not its own learning rule.

Use 512 unselected starts with balanced first sides. Preserve all records through five 2,048-episode blocks. The timely side follows A, B, neither, A, B. On the closed block score the previous B side. Keep the external outcome law fixed. Report the share spent on the timely side and current and future accuracies across both sides in the last 1,024 episodes of each block. The primary metric is the per-start mean share over the four open late windows. Also count starts over one half in all four. Show switch transients. Estimate descriptive Monte Carlo intervals using independent starts. Use seed 1 in [seeds.txt](seeds.txt), with separate action, environment and measurement streams.

## Comparisons

* Use a fair schedule. Store the complete archive with late Z instead of the available C. Compare with loss of access only at the eventual forecast while the memory is unchanged. Check paired decisions in that knockout. Disable writes, mirror the output, or restrict replay to the current slot. Check the effect of deleting each coordinate of the replayed triples.
* Compete with a lesson that gives a perfect answer now and no advantage later. Preserve the five slots on each side. Vary how many later questions the other lesson can answer. Test whether equal numbers of timely slots at different times give a preference. Test a compressible but redundant competitor against the genuinely informative lesson.
* Derive a stationary prediction if practical, accounting for voluntary sampling. Include an independent implementation or literal action replay, negative controls and a counterexample. Use later seeds for comparisons. Do not select starts for success.

## Stronger target

A repeatable correlation with a later event could explain this entire series. A stronger test should require a choice on a previously untried path, including a change learned far from the original lesson. Separate public logs will specify any further experiments after these results. Distinguish an implicit structural bias toward repeatability from discovering a purpose or valuing the future for its own sake.
