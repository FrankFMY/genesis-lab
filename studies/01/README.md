# Genesis 1.0 · What an observer can recover from a finite world

**Author** · [Artem Prianishnikov](https://github.com/FrankFMY)  ·  [Method and tools](https://github.com/FrankFMY/genesis-lab/blob/main/README.md#method-and-tools)

[English brief · PDF](https://github.com/FrankFMY/genesis-lab/blob/main/papers/Genesis-01.pdf) · [Full report · RU](Genesis-Report.md)

How many states can an observer distinguish? A catalogue of 1,254 small reversible maps shows how the answer changes when a reliable start marker becomes available.

From the repository root, run `python scripts/restore.py --edition 1 --out recovered` to unpack the complete study into a fresh directory. See the [reproduction guide](https://github.com/FrankFMY/genesis-lab/blob/main/README.md#reproduce).

## Что можно узнать о мире изнутри

Сначала прочитайте Genesis-Report.md. Для воспроизведения распакуйте архив в отдельную папку, откройте в ней терминал и выполните `python3 run.py`. Требуется обычный Python 3.10+ без пакетов. Проверено на Python 3.15.2, macOS arm64. Скрипт перезапишет CSV рядом с собой. Для проверки готовых таблиц и запуска пяти тестов используйте `python3 -m unittest -v`. Внешних сетевых запросов нет. Для сверки случайных прогонов используйте ту же версию Python. Таблицы CSV в UTF-8 с разделителем запятая и точкой в дробях.

| Файл | Назначение |
|---|---|
| observer.py, genesis.py | Однобитный агент, точные классы, первичные испытания |
| walker.py, directed.py | Агент с локальной записью, активная и случайная стратегии |
| controls.py | Двойники, периодические метки, контроль отклика |
| stress.py | Повторные визиты, корреляция ошибок и лимиты |
| replication.py | Два повторных расчёта из переписки |
| test_genesis.py | Проверка результатов, полный перебор малых графов |
| validation.log | Вывод контрольного запуска |
| classes.csv, exact.csv | Карта классов и сводка, n=all объединяет размеры |
| trials.csv, summary.csv, trace.csv | Основные серии и один протокол, команды 0–3 движение, 4 установить, 5 прочитать |
| directed_runs.csv, directed_summary.csv | Полные испытания направленных графов и сводка |
| periods.csv, second_sensor.csv, challenge.csv | Контрольные серии, варианты internal и wrapper парные |
| stress_runs.csv, stress_summary.csv | Серии ошибок, votes=-5 означает перевес на пять |
| composition.csv, selection.csv, reversible.csv | Проверка прошлых расчётов |

Статусы correct или exact — верны все достижимые переходы, wrong — карта выдана с ошибкой, abstain — отказ, budget или timeout — исчерпан лимит. В summary.csv и stress_summary.csv столбец exhausted считает исчерпания лимита. Затравки основной серии задаются в genesis.py формулой 100000*n+run. Контрольные графы cover и mirror детерминированы. Сценарии с одинаковыми seed предназначены для парных сравнений. Отдельные строки не следует считать независимыми репликациями разных физических миров.
