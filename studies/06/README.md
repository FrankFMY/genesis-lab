# Genesis 6.0 · Unique fixed points under local interventions

**Author** · [Artem Prianishnikov](https://github.com/FrankFMY)  ·  [Method and tools](https://github.com/FrankFMY/genesis-lab/blob/main/README.md#method-and-tools)

[English brief · PDF](https://github.com/FrankFMY/genesis-lab/blob/main/papers/Genesis-06.pdf) · [Full report · RU](Genesis-6-Report.md) · [Offline lab · RU](Genesis-6-Lab.html)

Exhausting 4,096 binary wiring tables yields 744 with a unique outcome for all allowed local operations. Of these, 64 have no participant with a constant input.

From the repository root, run `python scripts/restore.py --edition 6 --out recovered` to unpack the complete study into a fresh directory. See the [reproduction guide](https://github.com/FrankFMY/genesis-lab/blob/main/README.md#reproduce).

## Когда уравнение с обратной связью имеет единственное решение?

Откройте Genesis-6-Report.md и Genesis-6-Lab.html. Лаборатория содержит все 744 таблицы, работает без сети и требует JavaScript. Для воспроизведения используйте распакованную копию. Скрипт перезапишет расчётные таблицы и HTML.

## Запуск

Проверено на Linux, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, g++ 14.2.0, Node.js 24.24.0. Нужен C++17 с поддержкой __builtin_ctz, например GCC или Clang. Компилятор выбирается через CXX, по умолчанию c++. Дополнительная проверка HTML выполняется последней командой.

    python3 -m venv .venv
    source .venv/bin/activate
    python3 -m pip install -r requirements.txt
    python3 run.py
    node lab_test.cjs

В другом окружении возможны отличия младших разрядов, особенно у численных матричных расчётов, и переводов строк. Проверка numeric.sha256 в конце намеренно строгая. Основная логика также проверяется через tests.py. Самостоятельная контрольная проверка для четырёх переменных запускается через python3 verify4.py при наличии excluded4.csv. Сжатые данные архива при распаковке займут около 20 МБ.

## Материалы

- PLAN.md, SOURCE_PLAN.md и четыре файла *.sha256 помимо numeric.sha256 указывают, какие части протокола были записаны локально. Жеребьёвки повторяются из файлов *seed. Скрипт draw.py воспроизводит draw.json. Внешней временной метки нет.
- census.py и decision.py задают класс законов и минимаксные деревья. learn.py создаёт laws.csv и overview.json. Нумерация с нуля. Во внутреннем целом A — младший бит, B — следующий и C — старший. Строка law — восемь чисел в порядке адресов от 0 до 7, каждое от 0 до 7. Не теряйте ведущие нули. В HTML и в строках игры показан порядок ABC. Например, внутреннее 1 соответствует 100, внутреннее 4 соответствует 001.
- monitor.py вычисляет monitor.csv и schedules.csv. В таблице каждая пара законов и все моменты смены учтены через промежутки между различающими пробами. stable_reads — число обращений при отсутствии тревоги. fixed_free делает их бесплатно. Резерв на дообучение в бюджет наблюдения не входит. В schedules.csv адреса и шаги сопоставляются по позиции.
- loop.py записывает loops.json и merges.csv. dynamics.py проверяет профили и динамику. В dynamics.csv функции кодируются числами 0, 1, 2, 3 для постоянного нуля, инверсии, копирования и постоянной единицы соответственно. sync.py рассчитывает words.csv.
- four.cpp сохраняет four.txt через запускающий скрипт и пишет excluded4.csv. В последнем есть и данные пробного поиска длин 12, 13 и неполного поиска 15. Для доказательства нижней границы используются только строки длины 14. Каждая шестнадцатеричная цифра закона задаёт четыре конечных бита по одному адресу, A — младший бит, D — старший. more.cpp считает периоды. verify4.py заново проверяет все записи длины 14 и пересчитывает количество законов другим способом.
- game.py записывает все 255 наборов настроек в supports.csv, формулу в leak.csv, демонстрацию в game_trials.csv и сводку в game.json. Столбец selected помечает выигрыш обычного устройства. Строки не удаляются. source.py создаёт sources.csv. robust.py создаёт robust.csv и robust.json. Счётчики относятся к отдельным сериям.
- quantum.py моделирует идеальное квантовое измерение. quantum.csv содержит округлённые расстояния и условные корреляции для четырёх исходов. vbc.py сводит округлённые опубликованные результаты в vbc.csv. Первичные журналы детекторов в архив не входят.
- build_lab.py соединяет lab.in с таблицами. lab_test.cjs проверяет скрипт лаборатории с имитацией элементов страницы. repeat.log содержит вывод пересчёта в чистом каталоге.
