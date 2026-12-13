# Дерево Фенвика — приложение на PyQt5

    pip install -r requirements.txt
    python main.py

Файлы:
- `main.py` — весь интерфейс (окно, трассировка шагов, рисование схемы);
- `fenwick_tree_0.py`, `fenwick_tree_1.py` — реализации дерева (0- и 1-индексация);
- `twodim_fenwick_tree.py` — двумерное дерево Фенвика (в интерфейс не подключено);
- `benchmark.py` — эксперименты главы 3 (нужен `pip install matplotlib` для графиков);
- `results.json`, `plots/` — результаты последнего запуска `benchmark.py`.

Тесты (17 штук): `python -m unittest discover -s tests -v`

Эксперименты: `python benchmark.py`, затем `python benchmark.py --plots`
