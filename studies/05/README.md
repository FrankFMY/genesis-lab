# Genesis 5.0 · When periodic prediction displaces observation

**Author** · [Artem Prianishnikov](https://github.com/FrankFMY)  ·  [Method and tools](https://github.com/FrankFMY/genesis-lab/blob/main/README.md#method-and-tools)

[English brief · PDF](https://github.com/FrankFMY/genesis-lab/blob/main/papers/Genesis-05.pdf) · [Full report · RU](Genesis-5-Report.md) · [Offline lab · RU](Genesis-5-Lab.html)

A deterministic four-phase signal admits permanent synchronisation with six controller states. An unobserved change of phase exposes the cost of switching off the sensor.

From the repository root, run `python scripts/restore.py --edition 5 --out recovered` to unpack the complete study into a fresh directory. See the [reproduction guide](https://github.com/FrankFMY/genesis-lab/blob/main/README.md#reproduce).

## Часы, которые перестали смотреть на мир

Начните с Genesis-5-Report.md. Genesis-5-Lab.html работает без сети. Сохраните локально и откройте с разрешённым JavaScript.

## Повторить численные результаты

Проверено на Linux, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, g++ 14.2.0. Для проверки HTML-логики использован Node.js 24.24.0. Команды для виртуального окружения на Linux или macOS приведены ниже. На macOS нужен компилятор с C++17, например Apple Clang. Без OpenMP пересчёт дольше.

    python3 -m venv .venv
    source .venv/bin/activate
    python3 -m pip install -r requirements.txt
    python3 run.py
    node lab_test.cjs

Последняя команда необязательна. run.py перезаписывает CSV и создаёт журналы *.txt. Для другого компилятора можно задать CXX, а для последовательного исполнения — SERIAL=1. При отличиях в округлении на другой платформе итоговые контрольные суммы могут отличаться. Перед запуском с изменениями работайте в копии, так как run.py проверяет зафиксированные файлы и эталонные суммы. Для проверки с иными параметрами потребуется отдельная серия и отдельные контрольные суммы. Запись результатов воспроизводимого запуска в исходной среде находится в repeat.log.

## Что лежит в архиве

- PLAN.md, PLAN2.md и PLAN3.md содержат последовательные локальные протоколы. Файлы *seed, draw.py и draw.json фиксируют случайный выбор. freeze*.sha256 и numeric.sha256 содержат контрольные суммы.
- world.h, search.cpp и pre.cpp отвечают за первую серию. analyze.py независимо пересчитывает ожидания. history.csv хранит лучший на старте и в 7 контрольных поколениях каждого поиска. results.csv содержит 1 920 победителей. summary.csv даёт средние по группам. p указан в процентах. lock равен −1, если цикл не удовлетворяет критерию даже после переходного участка. Поле clock требует lock от 0 до 8. net, acc и rate означают чистый выигрыш, долю правильных решений и частоту проверок. base, reset, invert и fast относятся к 64 шагам после 37 решений.
- В строках dna каждая тройка шестнадцатеричных цифр задаёт режим и два адреса. Режимы 0 и 1 — слепое действие и первый адрес. Для m ≥ 2 действие равно биту с индексом x числа m−2, адрес выбирается по x. Сохраняйте dna и gate как строки, иначе можно потерять начальные нули.
- gate.cpp и gates.csv относятся к поиску расписания. В строке gate для каждого состояния указаны два шестнадцатеричных символа по значениям случайного бита, каждый код равен 2 × адрес + флаг измерения. Переменная q в gates.csv и gate_results.csv выражена в процентах за историю. Строки run в gate_results.csv — ручные конструкции с длиной серии rep.
- shock.py рассчитывает bounds.csv и gate_results.csv. В bounds.csv показано оптимальное расписание в послабленной задаче на ветви отрицательных показаний. patterns.py перебирает 64 образца в patterns.csv. panel.py создаёт panel.csv для 1 200 наборов и 15 комбинаций на каждом. Здесь q — доля, 0,01 соответствует одному проценту.
- combine.py и mask.py строят combined.csv и mask.csv. Маска разрешает переход расписания при установленном бите с индексом 2x+y предсказанной пары. scaling.py создаёт scaling.csv. tests.py содержит 12 проверок. lab_test.cjs исполняет скрипт HTML в Node.js с имитацией элементов страницы. Этот тест не проверяет вёрстку.
