# English papers · Genesis Lab

[Study index](../README.md#study-index) · [Data and code snapshot](https://github.com/FrankFMY/genesis-lab/tree/3f9e1425878e04929136d669f84f45f6163f815d) · [Citation](references.bib) · [На русском](../docs/README.ru.md)

## Main article

**[Identical reports, opposite effects of source selection](Corroboration.pdf)** · six pages · 1 January 2027

This paper isolates experiment VI of [study 23](../studies/23/README.md). Sections 2–3 give the coupling argument, the sharp accuracy interval under conditional exchangeability and the two-model regret calculation. Sections 4–5 describe a different information regime in which a finite controller learns which button to press. The [full technical note](Genesis-23.pdf) also covers experiments I–V.

| Claim or figure | Evidence | What to check |
|---|---|---|
| Equal transcripts for every policy | Proposition 1, [generator](../studies/23/consensus.cpp), [paired counts](../studies/23/results/consensus_twin.csv) | The target never enters a policy input. The counts concern only the implemented policies. |
| Accuracy bounds and regret | Propositions and decision analysis, [exact certificate](../studies/23/certificate.py) | The sharp range assumes conditional exchangeability. The regret game compares exactly two models. |
| Request shares and accuracy | Figure 2 and Table 3, [time bins](../studies/23/results/consensus_bins.csv), [counts](../studies/23/results/consensus.csv) | Each stage resets the window index while the memory persists. |
| Source substitution | Figure 3 and Table 4, [design](../studies/23/CONTRAST.md), [per-start counts](../studies/23/results/contrast_starts.csv) | Preserve the actual consultation times and prior tables. Ties are integrated. |

The full experiment suite is exploratory. The fixed-history comparison was added after the initial design. There has been no independent peer review.

## Editions and sources

The [index](../README.md#study-index) pairs each English PDF with its original report. Studies 01–09 are one-page briefs of selected findings. Their English sources are in [briefs](briefs/). Studies 10–23 use the complete technical arguments from each study’s English `REVIEW.md`, with mathematical typesetting, new headings and common authorship and source information. The scope of these notes can differ from the Russian reports. The Russian materials include additional experiments and interactive demonstrations.

References in the English PDFs point to a fixed research snapshot. That snapshot predates the English typesetting. Use the current repository to obtain the typesetting code. The underlying data and analysis programs live in [studies](../studies/).

## Rebuild or check

From the repository root, using Python 3.12 with assertions enabled, check the distributed copies and recompute the plotted values from the archived tables.

```sh
sha256sum -c papers/SHA256SUMS
python papers/measurements.py --check
python papers/figure.py --check
```

Build in a fresh writable checkout. The English edition uses Pandoc 3.1.11.1 and XeLaTeX with Latin Modern, Unicode Math, TikZ and standard LaTeX packages from TeX Live. The article does not require Pandoc. `measurements.py` and `figure.py` use the Python standard library. The source of Figure 1 is embedded in [Corroboration.tex](Corroboration.tex). Figures 2 and 3 use disjoint time bins and per-start counts, respectively.

```sh
cd papers
python measurements.py
python figure.py
xelatex -halt-on-error Corroboration.tex
xelatex -halt-on-error Corroboration.tex
python notes.py --out rebuilt
```

Use `python notes.py 15 23 --out rebuilt` to build two specified studies. Running without `--out` replaces the English note PDFs in this directory. The supplied checksums identify distributed files. TeX versions, fonts and PDF metadata can change the bytes of a local build. Compare the mathematical content and the input tables when testing another toolchain. The [research reproduction instructions](../README.md#reproduce) describe separate checks on the computations.

## Credits and terms

Artem Prianishnikov proposed and directed the studies. ChatGPT designed and implemented the experiments, performed the analyses and drafted the text and figures. For the scope of MIT, CC BY 4.0 and third-party material, including Pierre Auger Open Data, see [licensing](../README.md#licensing).
