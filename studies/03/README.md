# Genesis 3.0 · Finding hidden memory with a finite query budget

**Author** · [Artem Prianishnikov](https://github.com/FrankFMY)  ·  [Method and tools](https://github.com/FrankFMY/genesis-lab/blob/main/README.md#method-and-tools)

[English brief · PDF](https://github.com/FrankFMY/genesis-lab/blob/main/papers/Genesis-03.pdf) · [Full report · RU](Genesis-3-Report.md) · [Offline lab · RU](Genesis-3-Lab.html)

A continuous traversal identifies a bounded suffix rule by covering every input window. The brief isolates this exact construction from the broader experiments on learning from counterexamples.

From the repository root, run `python scripts/restore.py --edition 3 --out recovered` to unpack the complete study into a fresh directory. See the [reproduction guide](https://github.com/FrankFMY/genesis-lab/blob/main/README.md#reproduce).

## Как обнаружить, что мир помнит больше, чем кажется

Откройте Genesis-3-Report.md и Genesis-3-Lab.html. Лаборатория автономная, не обращается в сеть. В ней можно установить любой из 32 вариантов скрытого условия либо бросить жребий. Это наглядная версия последнего опыта, не воспроизведение всего исследования.

Для полного повторения распакуйте в отдельный каталог. Запустите python3 run.py. Требуется Python 3.10+ без пакетов, проверено на Python 3.15.2 macOS arm64. Повторный запуск заменит расчётные таблицы и протоколы в этом каталоге. Время и точное воспроизведение случайных последовательностей зависят от реализации Python. Для отдельных проверок выполните python3 validate.py и при наличии Node — node check.cjs. Восемь тестов включают повторное обучение. Не редактируйте замороженные файлы перед повтором. Оригинальные семена сохранены, поэтому генерация при повторе детерминирована.

| Файлы | Содержание |
|---|---|
| PLAN.md, frozen.json, freeze.py | Первичный протокол и локальные контрольные суммы |
| pilot.seed, test.seed, draw.json | Стартовые числа и жеребьёвка дополнительных серий |
| agent.py, worlds.py | Агент и внешний симулятор с оценщиком |
| study.py, analyze.py | Случайные испытания и статистический анализ |
| pilot.csv, test.csv | Построчные результаты. Семена и witness следует импортировать как текст |
| *_summary.csv, *_contrast.csv | Сводки и точное сравнение политик |
| pilot_*.json, test_*.json | Полные протоколы экземпляра 0 каждого семейства при 3 действиях и 5 000 единицах, направленная стратегия |
| extra.py, rare.csv, trap.csv, lag.csv, lag_summary.csv | Редкое условие, необратимость и запаздывание |
| continuous.py, continuous.csv | Определение глубины и конструктивный двойник |
| defect.py, defects.csv | Полнота обнаружения исключения |
| validation.log, run.log | Проверки основного и повторного запуска |

Столбцы test.csv. reachable — достижимые места, minimum — минимальное число различимых состояний, learned — размер последней полной гипотезы, rounds — число замыканий, exact — точное равенство всех выходов из старта, witness — кратчайшая строка опровержения либо дефис при эквивалентности. status=budget означает остановку по лимиту, даже если получена правильная модель. tag содержит скрытую строку, глубину или размер листа в применимых семействах. Только оценщик видит tag. В истории JSON шаг описан как [стоимость, число состояний, опровержение, новый тест]. Третий и четвёртый элементы равны null при отсутствии законченного уточнения.
