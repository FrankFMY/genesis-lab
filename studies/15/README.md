# Genesis 15.0 · Parity as a proxy for the number of available actions

[English technical note · PDF](../../papers/Genesis-15.pdf) · [Report · RU](Genesis-15-Report.pdf) · [Proofs in English](REVIEW.md) · [Offline lab · RU](Genesis-15-Lab.html) · [Research log](PLAN.md) · [Standalone check](certificate.py)

A system with no reward, loss function, mortality, or survival instruction can appear to prefer more reliable future actions. In the main example the result holds for every odd m ≥ 3. A transfer test with 13 buttons reveals the mechanism. A local wave detects the parity of the component it touched. That proxy can favour the less capable door. The gate, representation of the world, signal semantics and evaluation are supplied by the experimenter.

## Reproduce

Run commands in this directory on a writable copy. Python assertions must be enabled.

| Command | Purpose |
|---|---|
| `python certificate.py` | Small, self-contained check with the standard library only |
| `python verify.py` | Check consistency of the distributed data |
| `python run.py --quick` | Both checks and four offline lab scenarios under Node.js |
| `python run.py --data` | Regenerate all 26 evidence files, including both C++ scans, and verify them |
| `python run.py` | Regenerate evidence, rebuild the lab, run checks |
| `python run.py --quick --pdf` | Check existing results and rebuild the report with the optional dependencies |
| `sha256sum -c SHA256SUMS` | Check the supplied files on Linux |

Tested on Linux with Python 3.12.16, g++ 14.2.0 and Node.js 24.24.0. CXX can specify a C++17 compiler. The optional report build uses requirements-report.txt and IBM Plex Sans. Set PLEX_DIR to a directory containing IBMPlexSans_400Regular.ttf and IBMPlexSans_700Bold.ttf. Viewing the PDF requires neither. Data generation uses no network, external libraries or earlier releases. Repeat runs overwrite generated files. The HTML checks exercise JavaScript and a simulated DOM, without a visual browser test.

## Data map

- screen.cpp and independent.cpp enumerate every local table by reflection with visited states and by full labelled rings with two-speed cycle detection. screen.csv and independent.csv give the cumulative counts. b2_n6 through b3_n20 record identifiers after the first pair and the 12 and 20 cutoffs. The field n is the last newly added test length. Odd/even labels after the very first single length indicate a provisional direction.
- experiment.py independently runs all final survivors on full rings. survivors.csv contains their extrema. orbit.csv and waves.json retain representative trajectories. templates.csv lists the two sufficient subfamilies. The first two seeds choose representatives uniformly within sign among 20-length finalists sorted by ID. The third drives label permutations in trials.py. Other seeds are reserved.
- mixtures.csv and transfer.csv use equal weight per pair of integer partitions and independent uniform starting vertices. The higher M door is A in unequal pairs. For equal M, left and right reflect enumeration order only. score splits ties equally as an outside convention. faults.csv replaces a single state with either other value at each site and time from zero through n and checks the stable response after a further 4n steps, with a 5000-configuration cap. All cases returned. free.csv enumerates all binary starts by population k. No cap was reached in this test either.
- cards.py computes exact observation distributions. queries.csv is the single unknown door curve. critical.csv encodes path lengths separated by spaces. A negative number marks a whole cycle. info.csv gives the first informative and first certain budgets. The small direct run reconstructs the graph from the actual outcome pairs through m = 9.
- trials.py uses the visible incidence structure to drive cells. worlds.csv records the crossed actual, visible and unconnected cue assignments. cue.csv tests an extra connected pulse. sampling.csv and probes.csv group possible observations by how many buttons revealed both outcomes. noise.csv evaluates a separate external decoder. confound.py produces confound.csv and intervene.csv for the passive and interventional protocols.
- build_lab.py compiles lab.in with the two rule tables and exact query curve. check_lab.cjs compares trajectories with the Python output. paper.py builds the 14-page report.

## Старт на русском

Откройте отчёт, затем сохраните HTML и откройте его локально. В разделе «Две двери» выберите 13 против 3 + 3 + 3 + 4 и старт 10. У двери А шесть надёжно различимых действий, у Б пять. Устройство выберет Б. В разделе «Подмена причины» меняйте число принудительных нажатий и отслеживайте, когда можно отличить управление от общей причины.

Инициатор направления — Артём Прянишников. Конкретные модели, программная реализация, расчёты и текст подготовлены ChatGPT. Поиск по литературе был тематическим. Новизна не установлена, внешнего рецензирования и публичной пререгистрации не было.
