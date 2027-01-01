# Independent checks requested · Genesis 14 and 15

**Author** · [Artem Prianishnikov](https://github.com/FrankFMY)  ·  [Method and tools](../README.md#method-and-tools)

**Status on 31 December 2026** · Open for review. The computations reported here are internal. No external certification or priority claim is implied.

[Three one-page briefs · PDF](Genesis-14-15-Review.pdf) · [Discussion threads](https://github.com/FrankFMY/genesis-lab/issues) · [Original snapshot](https://github.com/FrankFMY/genesis-lab/tree/c4ead3eaf34b5f8d2d719b5a5f7774e57a2c0cba)

## Choose one question

| Area | What to check | Implementation |
|---|---|---|
| [14 · Finite automata](14.md) | Can any two distinct delay vectors be merged? Can a fixed word of three updates identify every initial state? | [check14.py](check14.py) |
| [15 · Graph sampling](15.md) | Is the fixed-size total variation calculation valid on unlabelled cards? Is there an earlier reference? | [check15.py](check15.py) |
| [14 and 15 · Behaviour](controls.md) | What would discriminate a response to wiring or parity from sensitivity to future control? | [check_controls.py](check_controls.py) |

For a fresh derivation, begin with the interface or experiment section of the relevant note. The notes give all assumptions. The supplied programs are optional. A result derived from the definitions using your own code, a counterexample on paper or a reference to an existing proof would each answer a different question.

## How to report a check

Reply in the relevant GitHub issue with the claim, revision and method. Please distinguish a proof check, an independent implementation, a repeat run of supplied code and a literature reference. State which cases you checked, what you found and which parts remain untested. For a discrepancy, a minimal input and the actual and expected outputs are ideal. Private replies will not be quoted publicly without permission.

## Repeat the calculations

From the repository root, run any one of these small checks with standard Python 3.10+ and assertions enabled. They import no project modules and read no result files.

```sh
python review/check14.py
python review/check15.py
python review/check_controls.py
```

[rebuild.py](rebuild.py) recreates the original data and HTML in fresh temporary directories using the supplied sources, without changing the research files. It requires Python 3.12, g++ with C++17 and Node.js. The program compares the set of output names and their SHA-256 digests. Both projects run their own consistency checks. It does not rebuild the reports.

```sh
python review/rebuild.py
```

The internal rebuild on Linux used Python 3.12.16, g++ 14.2.0 and Node.js 24.24.0. All 33 result files for study 14, all 26 for study 15 and both HTML pages matched byte for byte. This is a reproducibility check in one environment. The supplementary scripts test the two- and four-clock partitions, all 72 reduced preset cases, each graph size parameter from 3 to 9, the two wiring conditions and the 6- and 13-button examples.

## Rebuild the review sheets

Run `python review/briefs.py` from the repository root with ReportLab installed. Set `ARTIFACT_FONT_DIR` to a directory containing `ibm-plex-sans/IBMPlexSans_{400Regular,700Bold}.ttf` and `lora/Lora_{400Regular,700Bold}.ttf`. The script writes the three-page PDF alongside the source.

## Provenance

The baseline is [c4ead3e](https://github.com/FrankFMY/genesis-lab/commit/c4ead3eaf34b5f8d2d719b5a5f7774e57a2c0cba). The editorial revision on 1 January 2027 changed the presentation of the two studies. Their experimental code and results are unchanged. The one-coordinate scan and the preset lower bound, the parity proof of the graph identity and its even-size extension are additions in this review packet. The observation model, restrictions on the readout and possible alternative explanations matter to the conclusions.
