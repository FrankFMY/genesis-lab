# Genesis 4.0 · Allocating a scarce measurement under model uncertainty

**Author** · [Artem Prianishnikov](https://github.com/FrankFMY)  ·  [Method and tools](https://github.com/FrankFMY/genesis-lab/blob/main/README.md#method-and-tools)

[English brief · PDF](https://github.com/FrankFMY/genesis-lab/blob/main/papers/Genesis-04.pdf) · [Full report · RU](Genesis-4-Report.md) · [Offline lab · RU](Genesis-4-Lab.html)

A second sensor can distinguish a change of state from a change of instrument. The study compares probe schedules and tests how the conclusion fails when a longer memory is allowed.

From the repository root, run `python scripts/restore.py --edition 4 --out recovered` to unpack the complete study into a fresh directory. See the [reproduction guide](https://github.com/FrankFMY/genesis-lab/blob/main/README.md#reproduce).

## Frozen protocol

An editorial change to the final paragraph of [PLAN.md](PLAN.md) broke the pre-run check. This edition restores the original plan byte for byte. The original [frozen.json](frozen.json), seeds, analysis and results are unchanged. After unpacking, run `python3 freeze.py` in directory `04` to check the six committed files, then `python3 run.py` to reproduce the experiment.

## Когда проверять саму теорию

Откройте Genesis-4-Report.md. Файл Genesis-4-Lab.html — локальная интерактивная демонстрация 96 дополнительных историй. Перемещайтесь по времени и сравнивайте четыре разные стратегии. Это просмотр рассчитанных траекторий. «Новый жребий» выбирает готовый мир. Сеть не нужна.

Для повторного расчёта распакуйте в отдельный каталог. Из него запустите python3 run.py. Используется стандартная библиотека Python 3.10+, проверено на Python 3.15.2, macOS arm64. CSV и протоколы прогонов будут перезаписаны. Контрольные суммы исходного протокола проверяются перед запуском. Воспроизведение псевдослучайных рядов и формат файлов могут зависеть от версии Python. Быстрые тесты по готовым таблицам — python3 check.py. Демо пересобирается отдельно через python3 lab.py. Дополнительная проверка логики демо в Node — node demo.cjs. Визуальный макет в браузере не проверялся.

| Файлы | Содержание |
|---|---|
| PLAN.md, frozen.json, freeze.py | Локальная фиксация основной постановки |
| draw.json, pilot.seed, test.seed | Жеребьёвка и семена |
| agent.py, experiment.py, analyze.py | Грамматика, агент, среда, парное сравнение |
| catalog.csv | Битовые маски и фазы всех 725 версий |
| pilot*, test* | Сырые данные, сводки, контрасты, примеры историй |
| followup.py, audit.csv, fresh*, outside.csv | Аудит расхода, исправление, проверка нарушений |
| bounds.py, distance.csv | Все ориентации и сдвиги регулярного цикла |
| resources.py, notes.csv, resource.csv | Порча журнала и одна расходуемая проба |
| expand.py, economy.py и одноимённые CSV | Расширение модели, три или два обхода |
| check.py, run.log | Проверки и журнал повторного запуска |
| lab.py, template.txt, demo.cjs | Пересборка и тестирование демонстрации |

Поля test.csv: i — номер внутри семейства, time — число действий после калибровки, t0 — момент включения (для stable не используется), glitch — номер инверсии или ноль, count — число оставшихся версий, truth — истинная строка каталога, checks — израсходованные проверки, correct — единственная правильная версия, alarm — стабильность исключена, set_hex — битовая маска множества по номерам каталога. Семена и маски нужно импортировать как текст. В test_traces.json строки означают действие, первичное отклонение, контрольное отклонение либо null, размер множества и число проб. Строки с i=0 выбраны до испытания. В outside.csv meter и world обозначают фактическую причину, а не вывод агента. В expand.csv и economy.csv forced=1 — плановая проверка, matched — верна таблица, correct_with_source — также верен источник.
