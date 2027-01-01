# Genesis 2.0 · Return probes with one adversarial error

**Author** · [Artem Prianishnikov](https://github.com/FrankFMY)  ·  [Method and tools](https://github.com/FrankFMY/genesis-lab/blob/main/README.md#method-and-tools)

[English brief · PDF](https://github.com/FrankFMY/genesis-lab/blob/main/papers/Genesis-02.pdf) · [Full report · RU](Genesis-2-Report.md) · [Offline lab · RU](lab.html)

With one possible reading error, testing whether a hidden binary layer is reachable needs exactly six return readings on the three-site maps. The result uses four independent switch bits and exact motion.

From the repository root, run `python scripts/restore.py --edition 2 --out recovered` to unpack the complete study into a fresh directory. See the [reproduction guide](https://github.com/FrankFMY/genesis-lab/blob/main/README.md#reproduce).

## Как обнаружить скрытую часть мира

Откройте Genesis-2-Report.md. Для интерактивного опыта откройте lab.html в браузере без сети. Сравните «Сбой № 1» и «Скрывать второй слой» при мире 1001. Выбор мира и столбец истины доступны экспериментатору. Алгоритм получает только показания. Биты записаны от старшего к младшему.

Для полного пересчёта распакуйте в отдельный каталог. Команда `python3 run.py` из него перезапишет CSV и JSON в этом каталоге и проверит результат. Только стандартная библиотека, Python 3.10+, проверено на 3.15.2 macOS arm64. Случайные последовательности привязаны к версии Python. Быстрые тесты по готовым таблицам — `python3 -m unittest -v`. Дополнительный тест демо без браузера — `node check_demo.cjs`. Файл validation.log содержит вывод пересчёта на машине автора. Реального браузерного теста макета не проводилось.

| Скрипт | Данные |
|---|---|
| maplab.py | worlds.csv, exact.csv. Биты s, 26 видимых карт. Стоимость в одну сторону |
| optimum.py | optimum.csv, trees.json. Первая оптимизация со склейкой маршрутов |
| shortest.py | shortest.csv, shortest_trees.json. Кратчайшие маршруты, стоимость в обе стороны |
| robust.py | redundancy.csv. Верхние границы по трём приборам |
| noisy.py | noisy.csv и summary.csv. Первичный тест |
| mixture.py | fresh.csv и fresh_summary.csv. Новые стратегии и новые данные |
| twins.py | pairs.csv и pairs_summary.csv. Смена механизма отказа |
| test_lab.py | Семь автоматических проверок |

Узлы деревьев имеют ключ C/U/k, где C и U — битовые маски допустимых четырёхбитных состояний, k — оставшийся лимит. Корень 65535/0/6. Формат внутреннего узла [маска запроса, ключ при ответе 0, ключ при ответе 1], листа [0, решение]. Номера рёбер начинаются с 1, минус обозначает обратный шаг. Команды перехода 0 и 1 соответствуют перестановкам A и B. Обозначение s=0 означает три достижимых места. Ненулевое s означает шесть.

Дополнительная серия resource.py сохраняет resource.csv и выполняется в run.py после robust.py.
