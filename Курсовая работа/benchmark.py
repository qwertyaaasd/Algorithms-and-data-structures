"""
Эксперименты главы 3: сравнение дерева Фенвика с другими способами решения задачи RSQ
(сумма на отрезке + точечное изменение) и проверка оценки числа итераций.

Запуск:  python benchmark.py            (результаты сохраняются в results.json)
         python benchmark.py --plots    (по results.json строятся графики в папку plots/)
"""

import json
import random
import statistics
import sys
import time
import tracemalloc

from fenwick_tree_0 import FenwickTree0
from fenwick_tree_1 import FenwickTree1
from twodim_fenwick_tree import twodim_fenwick_tree


# структуры для сравнения (единый интерфейс: set, range_sum)

class SegmentTree:
    """Нерекурсивное (снизу вверх) дерево отрезков: массив из 2n элементов."""

    def __init__(self, a):
        self.n = len(a)
        self.t = [0] * self.n + list(a)             # листья лежат в t[n .. 2n-1]
        for i in range(self.n - 1, 0, -1):
            self.t[i] = self.t[2 * i] + self.t[2 * i + 1]

    def set(self, i, x):
        i += self.n
        self.t[i] = x
        while i > 1:                                # пересчитываем предков листа
            i >>= 1
            self.t[i] = self.t[2 * i] + self.t[2 * i + 1]

    def range_sum(self, l, r):
        res, l, r = 0, l + self.n, r + self.n + 1
        while l < r:
            if l & 1:
                res += self.t[l]
                l += 1
            if r & 1:
                r -= 1
                res += self.t[r]
            l >>= 1
            r >>= 1
        return res


class RecursiveSegmentTree:
    """Классическое рекурсивное дерево отрезков: массив из 4n элементов."""

    def __init__(self, a):
        self.n = len(a)
        self.t = [0] * (4 * self.n)
        self._build(a, 1, 0, self.n - 1)

    def _build(self, a, v, tl, tr):
        if tl == tr:
            self.t[v] = a[tl]
            return
        tm = (tl + tr) // 2
        self._build(a, 2 * v, tl, tm)
        self._build(a, 2 * v + 1, tm + 1, tr)
        self.t[v] = self.t[2 * v] + self.t[2 * v + 1]

    def set(self, i, x):
        self._set(1, 0, self.n - 1, i, x)

    def _set(self, v, tl, tr, i, x):
        if tl == tr:
            self.t[v] = x
            return
        tm = (tl + tr) // 2
        if i <= tm:
            self._set(2 * v, tl, tm, i, x)
        else:
            self._set(2 * v + 1, tm + 1, tr, i, x)
        self.t[v] = self.t[2 * v] + self.t[2 * v + 1]

    def range_sum(self, l, r):
        return self._sum(1, 0, self.n - 1, l, r)

    def _sum(self, v, tl, tr, l, r):
        if l > r:
            return 0
        if l == tl and r == tr:
            return self.t[v]
        tm = (tl + tr) // 2
        return (self._sum(2 * v, tl, tm, l, min(r, tm)) +
                self._sum(2 * v + 1, tm + 1, tr, max(l, tm + 1), r))


class NaiveArray:
    """Обычный массив: изменение за O(1), сумма на отрезке за O(n)."""

    def __init__(self, a):
        self.a = list(a)

    def set(self, i, x):
        self.a[i] = x

    def range_sum(self, l, r):
        return sum(self.a[l:r + 1])


class PrefixArray:
    """Массив префиксных сумм: сумма за O(1), изменение за O(n)."""

    def __init__(self, a):
        self.a = list(a)
        self.s = [0]
        for v in a:
            self.s.append(self.s[-1] + v)

    def set(self, i, x):
        d = x - self.a[i]
        self.a[i] = x
        for k in range(i + 1, len(self.s)):
            self.s[k] += d

    def range_sum(self, l, r):
        return self.s[r + 1] - self.s[l]


STRUCTURES = {
    "fenwick0": ("Фенвик (0-инд.)", lambda a: FenwickTree0(a)),
    "fenwick0_fast": ("Фенвик (0-инд., O(n))", lambda a: FenwickTree0(a, fast_build=True)),
    "fenwick1": ("Фенвик (1-инд.)", lambda a: FenwickTree1(a)),
    "segment2n": ("Дерево отрезков 2n", SegmentTree),
    "segment4n": ("Дерево отрезков 4n (рекурс.)", RecursiveSegmentTree),
    "naive": ("Обычный массив", NaiveArray),
    "prefix": ("Массив префиксных сумм", PrefixArray),
}
SLOW = ("naive", "prefix")        # структуры с линейной операцией — только для небольших n


# Измерения

def make_data(n, ops, seed):
    rnd = random.Random(seed)
    a = [rnd.randint(0, 1000) for _ in range(n)]
    queries = []
    for _ in range(ops):
        l = rnd.randrange(n)
        queries.append((l, rnd.randrange(l, n)))
    updates = [(rnd.randrange(n), rnd.randint(0, 1000)) for _ in range(ops)]
    return a, queries, updates


def time_per_op(func, items, repeats):
    """Среднее время одной операции (мкс); берётся медиана по нескольким повторам."""

    runs = []
    for _ in range(repeats):
        start = time.perf_counter()
        for args in items:
            func(*args)
        runs.append((time.perf_counter() - start) / len(items) * 1e6)
    return statistics.median(runs)


def measure(name, n, ops, repeats):
    a, queries, updates = make_data(n, ops, seed=n)
    factory = STRUCTURES[name][1]
    builds = []
    for _ in range(repeats):
        start = time.perf_counter()
        obj = factory(a)
        builds.append(time.perf_counter() - start)
    # проверка корректности: все структуры обязаны давать один и тот же ответ
    ref = NaiveArray(a)
    for l, r in queries[:200]:
        assert obj.range_sum(l, r) == ref.range_sum(l, r)
    return {
        "query_us": time_per_op(obj.range_sum, queries, repeats),
        "update_us": time_per_op(obj.set, updates, repeats),
        "build_s": statistics.median(builds),
    }


def memory_mb(factory, a):
    """Память, выделенная при построении структуры (исходный массив создан заранее)."""

    tracemalloc.start()
    obj = factory(a)
    current, _ = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    del obj
    return current / 2 ** 20


def fenwick_t_only(a):
    """Только массив T (без копии исходного массива). Построение за O(n) для 0-индексации."""

    t = list(a)
    n = len(a)
    for i in range(n):
        j = i | (i + 1)
        if j < n:
            t[j] += t[i]
    return t


def fenwick1_t_only(a):
    """Только массив T для 1-индексации. Построение дерева за O(n)."""

    n = len(a)

    # дополнительная нулевая позиция
    t = [0] + list(a)

    for i in range(1, n + 1):
        j = i + (i & -i)

        if j <= n:
            t[j] += t[i]

    return t



def iterations(n, samples, rnd):
    """Число итераций циклов prefix_sum и add (0-индексация) на случайных позициях."""

    q, u = [], []
    for _ in range(samples):
        r = rnd.randrange(n)
        c = 0
        while r >= 0:
            c += 1
            r = (r & (r + 1)) - 1
        q.append(c)
        k = rnd.randrange(n)
        c = 0
        while k < n:
            c += 1
            k |= k + 1
        u.append(c)
    return {"n": n, "q_mean": statistics.mean(q), "q_max": max(q),
            "u_mean": statistics.mean(u), "u_max": max(u)}



def twodim_experiment():
    """Двумерное дерево Фенвика и перебор элементов прямоугольника «в лоб»."""

    out = []
    for n in (100, 300):
        rnd = random.Random(n)
        a = [[rnd.randint(0, 9) for _ in range(n)] for _ in range(n)]
        start = time.perf_counter()
        f = twodim_fenwick_tree(a)
        build = time.perf_counter() - start
        qs = [(rnd.randint(1, n // 2), rnd.randint(1, n // 2), rnd.randint(n // 2, n), rnd.randint(n // 2, n))
              for _ in range(20000)]
        for x1, y1, x2, y2 in qs[:100]:              # проверка корректности
            assert f.range_sum(x1, y1, x2, y2) == sum(a[i][j] for i in range(x1 - 1, x2) for j in range(y1 - 1, y2))
        start = time.perf_counter()
        for q in qs:
            f.range_sum(*q)
        query = (time.perf_counter() - start) / len(qs) * 1e6
        start = time.perf_counter()
        for x1, y1, _, _ in qs:
            f.add(x1, y1, 1)
        add = (time.perf_counter() - start) / len(qs) * 1e6
        start = time.perf_counter()
        for x1, y1, x2, y2 in qs[:200]:
            sum(a[i][j] for i in range(x1 - 1, x2) for j in range(y1 - 1, y2))
        brute = (time.perf_counter() - start) / 200 * 1e6
        out.append({"n": n, "build_s": build, "query_us": query, "add_us": add, "brute_us": brute})
        print(out[-1], flush=True)
    return out

def run_all():
    res = {"python": sys.version.split()[0], "time": {}, "memory": {}, "iterations": [], "extreme": []}

    sizes = [10 ** 3, 10 ** 4, 10 ** 5, 10 ** 6]
    for n in sizes:
        res["time"][n] = {}
        for name in STRUCTURES:
            if name in SLOW and n > 3 * 10 ** 4:
                continue
            ops = 10 ** 5 if name not in SLOW else (2000 if n >= 10 ** 4 else 10 ** 4)
            repeats = 3 if n <= 10 ** 5 else 2
            res["time"][n][name] = measure(name, n, ops, repeats)
            print(n, name, res["time"][n][name], flush=True)

    n = 10 ** 6
    rnd_data = random.Random(1)
    a = [rnd_data.randint(0, 1000) for _ in range(n)]
    res["memory"] = {
        # только внутренний массив T
        "fenwick_t_only_0": memory_mb(fenwick_t_only, a),
        "fenwick_t_only_1": memory_mb(fenwick1_t_only, a),

        # полноценные объекты классов
        "fenwick_class_0": memory_mb(STRUCTURES["fenwick0"][1], a),
        "fenwick_class_1": memory_mb(STRUCTURES["fenwick1"][1], a),

        # деревья отрезков
        "segment2n": memory_mb(SegmentTree, a),
        "segment4n": memory_mb(RecursiveSegmentTree, a),
    }
    print(res["memory"])

    rnd = random.Random(7)
    for m in range(4, 21):
        res["iterations"].append(iterations(2 ** m, 3000, rnd))
    for n in (10 ** 5, 10 ** 6):
        res["iterations"].append(iterations(n, 3000, rnd))
    # крайние случаи для n = 2^m: лучший и худший
    for m in (4, 10, 20):
        n = 2 ** m
        worst_q = 0
        r = n - 2                                    # r + 1 = 2**m - 1: все единицы
        while r >= 0:
            worst_q += 1
            r = (r & (r + 1)) - 1
        worst_u, k = 0, 0                            # k = 0: максимум шагов вверх
        while k < n:
            worst_u += 1
            k |= k + 1
        res["extreme"].append({"m": m, "n": n, "worst_query": worst_q, "worst_update": worst_u})
    res["twodim"] = twodim_experiment()
    with open("results.json", "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return res


def plots():
    import os
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from math import log2

    res = json.load(open("results.json", encoding="utf-8"))
    os.makedirs("plots", exist_ok=True)
    plt.rcParams.update({"font.size": 10, "axes.grid": True, "grid.alpha": 0.3})

    its = res["iterations"][:17]                     # n = 2**4 ... 2**20
    xs = [log2(d["n"]) for d in its]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(xs, [d["q_max"] for d in its], "o-", label="запрос, максимум")
    ax.plot(xs, [d["q_mean"] for d in its], "o--", label="запрос, среднее")
    ax.plot(xs, [d["u_max"] for d in its], "s-", label="изменение, максимум")
    ax.plot(xs, [d["u_mean"] for d in its], "s--", label="изменение, среднее")
    ax.plot(xs, [x + 1 for x in xs], "k:", label="log₂n + 1")
    ax.set_xlabel("log₂n")
    ax.set_ylabel("число итераций цикла")
    ax.legend()
    fig.tight_layout()
    fig.savefig("plots/iterations.png", dpi=200)
    plt.close(fig)

    for key, title, fname in (("query_us", "Время суммы на отрезке, мкс", "time_query.png"),
                              ("update_us", "Время точечного изменения, мкс", "time_update.png")):
        fig, ax = plt.subplots(figsize=(7, 4))
        for name in ("fenwick0", "fenwick1", "segment2n", "segment4n", "naive", "prefix"):
            pts = [(int(n), v[name][key]) for n, v in res["time"].items() if name in v]
            ax.plot([p[0] for p in pts], [p[1] for p in pts], "o-", label=STRUCTURES[name][0])
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlabel("n")
        ax.set_ylabel(title)
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig("plots/" + fname, dpi=200)
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 3.6))
    mem = res["memory"]
    labels = [
        "Фенвик 0-инд\n(только T, n)",
        "Фенвик 1-инд\n(только T, n+1)",
        "Фенвик 0-инд(класс\nT и A, 2n)",
        "Фенвик 1-инд(класс\nT и A, 2n)",
        "Дерево отрезков\n(2n)",
        "Дерево отрезков\n(4n)"
        ]
    
    vals = [
        mem["fenwick_t_only_0"],
        mem["fenwick_t_only_1"],
        mem["fenwick_class_0"],
        mem["fenwick_class_1"],
        mem["segment2n"],
        mem["segment4n"]
        ]
    
    bars = ax.bar(labels, vals)

    ax.tick_params(axis="x", labelrotation=30)
    for label in ax.get_xticklabels():
        label.set_ha("right")

    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.5, f"{v:.6f}", ha="center")

    ax.set_ylabel("МБ (tracemalloc), n = 10⁶")
    fig.tight_layout()
    fig.savefig("plots/memory.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    if "--plots" in sys.argv:
        plots()
    else:
        run_all()
