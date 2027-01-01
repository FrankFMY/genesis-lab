# Genesis 12.0 · Feedback and memory repair in finite systems

**Author** · [Artem Prianishnikov](https://github.com/FrankFMY)  ·  [Method and tools](https://github.com/FrankFMY/genesis-lab/blob/main/README.md#method-and-tools)

[English technical note · PDF](https://github.com/FrankFMY/genesis-lab/blob/main/papers/Genesis-12.pdf) · [Methods and proofs](REVIEW.md) · [Full report · RU](Genesis-12-Report.pdf) · [Offline lab · RU](Genesis-12-Lab.html)

Two configurations can share the same visible damage and recover to different fixed points. Intervention on the hidden signal tests whether the stored information matters for recovery.

From the repository root, run `python scripts/restore.py --edition 12 --out recovered` to unpack the complete study into a fresh directory. See the [reproduction guide](https://github.com/FrankFMY/genesis-lab/blob/main/README.md#reproduce).

## Что сохраняет система

Вычислительное исследование, 31 декабря 2026 года. Серия Genesis, продолжение опыта 11 с новым законом взаимного влияния слоёв.

При неизменных локальных правилах и без награды внутри модели возникали узоры, возвращающиеся после повреждения. Для одного из найденных законов на кольцах любой длины, кратной пяти, доказано исправление любой одиночной инверсии в любом слое для специального семейства состояний. На длине десять при нулевом внутреннем слое и без видимого фрагмента 10001 в начале к этому семейству приводят 110 из 729 стартов. У другого закона один и тот же повреждённый видимый узор возвращается к разным формам в зависимости от прошлого. Смена только читаемого сигнала на один шаг меняет эти исходы местами.

Исследователь выбрал семейство законов, меры сохранения и интересные примеры. Свойства разных автоматов нельзя складывать в свойства одного агента. Возврат к прежней форме сам по себе не устанавливает внутреннего критерия выбора цели.

Внешней научной рецензии не было. Приоритет в литературе не заявляется.

## С чего начать

1. Откройте Genesis-12-Lab.html в браузере с JavaScript. Страница автономна. В «Самосборке» наблюдайте 12 шагов формирования из пустого Z и повредите один из 20 битов. В «Двух прошлых» выберите «Поменять местами». Затем проверьте, где перестаёт работать замена обратной связи записью.
2. В Genesis-12-Report.pdf на страницах 3–5 приведены минимальный пример и условия перебора. На страницах 6–8 разобраны риски и границы доказательства. На страницах 9–12 рассмотрены массовая выборка и доказательство восстановления обоих слоёв. На страницах 13–16 приведены контрпримеры, защита границы и ограничения вывода о мотивации.
3. Запустите python certificate.py в Python 3.10 или новее. Используется стандартная библиотека. Проверяются конкретные свидетели и конечные части доказательств, включая 60 инверсий из леммы о радиусе. Полный поиск всех законов проводится отдельно.
4. В PLAN.md записана последовательность постановок и добавлений. Это внутренний журнал, внешней предварительной регистрации нет. В REVIEW.md даны технические подробности по-английски.

## Воспроизведение

Для проверки уже готового выпуска в исходном каталоге архива выполните команды ниже. Сначала проверьте контрольные суммы. Требуются Python с включёнными assert, NumPy, SciPy и Node.js для проверки логики лаборатории. Расчёты выполняются локально. Доступ к сети не требуется после установки зависимостей.

```bash
sha256sum -c SHA256SUMS
python certificate.py
python -m pip install -r requirements.txt
python run.py --check
```

Полный перезапуск перезаписывает CSV и JSON в results и заново собирает HTML. Запускайте в отдельной копии. Для расчёта одних данных вместо полного запуска есть флаг --data. Время определяется главным образом двумя полными переборами для шести мест. Используйте Linux с g++ и OpenMP. При необходимости задайте переменные CXX и OMP_NUM_THREADS, по умолчанию используются g++ и шесть потоков. C++-файлы используют заголовок bits/stdc++.h из GCC.

```bash
python run.py
```

Проверенная среда — Linux x86-64, Python 3.12, NumPy 2.3.5, SciPy 1.17.0, g++ 14.2 в режиме C++17, Node.js 24. В повторной копии 64 файла результатов совпали побайтово. Для последних двух постановок повтор использовал repeat.py --scalar и robust.py --alt. При смене платформы последние цифры приближённых вероятностей могут меняться. Для редких исходов survival.csv округляет вероятности до 14 знаков после запятой. Ноль в этой таблице не доказывает невозможности.

Сборка PDF необязательна и требует ещё двух пакетов и двух файлов шрифта IBM Plex Sans, IBMPlexSans_400Regular.ttf и IBMPlexSans_700Bold.ttf. Задайте реальный каталог шрифтов в PLEX_DIR. В отчёте совмещены вычисляемые значения и подготовленный текст. При изменении условий эксперимента пересмотрите текст отдельно.

```bash
python -m pip install -r requirements-report.txt
PLEX_DIR=/path/to/fonts python paper.py
```

## Карта экспериментов

| Блок | Программы | Ключевые данные в results |
| --- | --- | --- |
| A, B | search.cpp, challenges.py | A0 и A1 с суффиксом _stats, challenges.csv, matrices.json |
| C | outside.cpp, shield.py, forever.py | C0 и C1, shield.csv, C_infinite.csv |
| D | goals.cpp, exact.cpp, independent.cpp | D5, D6, D8 и их сводки, exact6.csv, audit6.csv |
| E | tile.py | pulse.json, defects.csv, sequence.csv, tiling.csv, density.csv, multi.csv |
| F | forks.py, agency.py | forks.csv, agency.csv |
| G | guard.cpp, forever.py, gate.py | G0 и G1, G_witness.json, G_infinite.csv, coverage.csv, outgoing.csv, gate.json |
| H | hazard.py, probability.cpp, periodic.cpp | survival.csv, backward.csv, periodic.csv |
| I, J | bounds.py, blind.cpp, overlaps.py | tapes.csv, bounds.csv, words.csv, safe3.csv, safe27.csv, overlap.csv |
| K | repeat.py | repeated.csv, spacings.csv, switches.csv |
| L | robust.py | radius.csv, basins.csv |

Общие реализации одношагового перехода находятся в world.h и model.py. Скрипты certificate.py, verify.py и check_lab.cjs проверяют свидетелей, результаты и пользовательские сценарии. Числа битов записаны младшим разрядом слева, если показана цепочка нулей и единиц. В таблицах чаще используется десятичная запись. Позиции нумеруются с нуля. Журналы случайных миров содержат отфильтрованные строки и общие счётчики, а не все миллионы исходных состояний. Для восстановления потоков используйте run.py с исходными семенами.

Управляющие входы в лаборатории влияют только на чтение Z слоем S. Исключения обозначены явно, например в «Переключении» меняется сам Z. «Риск» использует рассчитанные значения. Остальные пять опытов считают траектории на устройстве. Тесты интерфейса выполнялись в Node.js с имитацией элементов страницы. Полного визуального теста в браузере не было.
