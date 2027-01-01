# Genesis 8.0 · Stopping rules for repeated readings of a shared trace

**Author** · [Artem Prianishnikov](https://github.com/FrankFMY)  ·  [Method and tools](https://github.com/FrankFMY/genesis-lab/blob/main/README.md#method-and-tools)

[English brief · PDF](https://github.com/FrankFMY/genesis-lab/blob/main/papers/Genesis-08.pdf) · [Full report · RU](Genesis-8-Final.pdf) · [Offline lab · RU](Genesis-8-Lab.html)

Repeated measurements of one imperfect trace retain an error floor. The brief derives the stopping cost. The longer report also covers partial observation and a separate example using Pierre Auger Open Data.

From the repository root, run `python scripts/restore.py --edition 8 --out recovered` to unpack the complete study into a fresh directory. See the [reproduction guide](https://github.com/FrankFMY/genesis-lab/blob/main/README.md#reproduce).

## Когда можно остановиться

Начните с Genesis-8-Final.pdf. В Genesis-8-Lab.html находятся три автономных интерактивных опыта. Откройте страницу локально в браузере с JavaScript. Для воспроизведения она не требует подключения к интернету. Кнопки источников ведут на внешние сайты. Полные доказательства и область применимости изложены в TECHNICAL.md. Условия использования измерений и сведения об изменениях есть в ATTRIBUTION.md.

## Воспроизведение

Работайте с распакованной копией. Пересчёт заменяет получаемые результаты внутри текущей копии. Внешние данные уже включены в объёме, необходимом для повторения. Команда проверки файлов со стандартной библиотекой Python имеет вид

    python3 run.py --check-only

Для полного пересчёта использованы Linux, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, GCC 14.2.0 с C++17 и OpenMP, Node.js 24.24.0. Вне исследовательской среды зависимости можно установить в отдельное окружение.

    python3 -m venv .venv
    source .venv/bin/activate
    python3 -m pip install numpy==2.3.5 scipy==1.17.0
    OMP_NUM_THREADS=6 python3 run.py

Параметр --quick пропускает сборку и прогон двух C++ программ. Параметр --no-js отключает тест JS. Для компилятора, поддерживающего встроенные функции GCC, но не поддерживающего OpenMP, укажите NO_OPENMP=1 и при необходимости CXX. Файл results.sha256 содержит 18 контрольных сумм. При другой вычислительной платформе последние цифры с плавающей точкой и формат CSV могут отличаться. Вариант --no-hash отключает только сверку файлов, математические проверки остаются. Не применяйте параметры Python или компилятора, отключающие assert.

Восстановление PDF дополнительно требует reportlab 4.4.10, fonttools и шрифты IBM Plex Sans. Укажите PLEX_DIR со шрифтами IBMPlexSans_400Regular.ttf и IBMPlexSans_700Bold.ttf. Достаточно вызвать python3 paper.py или добавить --paper при запуске run.py. Вёрстка PDF содержит зафиксированные числа для переданной версии. При изменении входных данных текст потребуется отредактировать отдельно.

## Состав и порядок проверки

- PLAN.md, SKY_PLAN.md, ORIGIN_PLAN.md, STOP_PLAN.md, WORD_PLAN.md — локальные планы по этапам, без внешнего заверения. seeds.json содержит системные начальные числа. Использованы ветви challenge, memory и agents. Остальные числа зарезервированы, отбор по ним не производился. Для демонстрации в HTML отдельные показы генерируются браузером.
- auger100.csv — выборка исходных наблюдений в градусах. sky.py заново формирует sky.json и sky_hist.csv. В JSON записаны направления осей, статистики и характеристики мощности. В таблице гистограммы интервалы задаются столбцами left и right. Контрольные неба восстанавливаются генератором, не загружаются из внешнего источника.
- ports.py проверяет доступ для трёх портов и пишет ports.csv, processes.csv и port_examples.json. Бит A младший, B средний, C старший. Строки law и answers нельзя преобразовывать в целые числа, поскольку важны начальные нули. forest.cpp группирует системы до четырёх портов включительно и печатает forest.txt через run.py. В forest.csv столбцы variants, without_first и depth_single_edge описывают одну группу, classes и laws дают кратности. Техническое приложение содержит общий вывод.
- decision.py решает задачу о цене наблюдения. В choices.csv коды ответов 0, 1, 2 означают «есть первый», «первого нет», «воздержаться». Пробы 0–11 следуют порядку масок из port_examples.json, 12–23 добавляют 12 к индексам и читают только скрытый бит. В policies.csv суммарные числа действий приведены без перевзвешивания, loss вычислен с весами соответствующей постановки. В shuffle.csv контроль выбирает случайный порядок. cost.json содержит минимакс и средние контроля.
- origin.py даёт origin.csv, threshold.csv, stopping.json и bellman.csv. Таблицы цен выражены в условных единицах. Случайные серийные эксперименты не являются записями физиологических или физических процессов.
- symmetry.cpp и check.h воспроизводят симметричный перебор. В symmetry.csv поля after24 и unresolved показывают остаток после первых 24 и после всех 16 764 законов соответственно. Поле unresolved означает, что требуется проверка отдельного контрпримера из certificates.csv. remaining.txt и эта таблица должны покрывать одинаковый набор. smt.py и generate_witness.py используются только для повторного поиска свидетелей в отдельной копии. Нужна системная библиотека libz3 с интерфейсом C. Для проверки готовых свидетельств она не требуется.
- validate.py сверяет весь основной угловой тест с альтернативной формулой, 744 таблицы с независимым критерием, журнал каждого решения агента, подсчёт симметричных представлений и все индивидуальные свидетельства.
- build_lab.py соединяет lab.in с числовыми таблицами. lab_test.cjs проверяет JavaScript на модели элементов страницы. Проверены три режима происхождения, все 744 варианта наблюдателя и оба сравнения небес. Визуальный браузерный рендер не проверялся. PDF проверен отдельно рендерингом всех страниц и извлечением текста.
