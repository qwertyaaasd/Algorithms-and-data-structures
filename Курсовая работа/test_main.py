"""Модульные тесты. Запуск:  python -m unittest discover -s tests -v
(нужна установленная PyQt5, так как main.py её импортирует)"""

import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fenwick_tree_0 import FenwickTree0
from fenwick_tree_1 import FenwickTree1
from main import make_steps, parse_array

A = [2, 1, 4, 3, 5, 7, 8, 1]


def nodes_of(steps):
    """Позиции узлов, которые проходит операция, по порядку."""
    return [s["node"] for s in steps if s["node"] is not None]


class TestTrees(unittest.TestCase):
    def test_example_trees(self):
        """Пример из теоретической части: A = [2, 1, 4, 3, 5]."""
        self.assertEqual(FenwickTree0([2, 1, 4, 3, 5]).t, [2, 3, 4, 10, 5])
        self.assertEqual(FenwickTree1([2, 1, 4, 3, 5]).t, [0, 2, 3, 4, 10, 5])

    def test_both_indexings_give_same_tree(self):
        a = [random.randint(-9, 9) for _ in range(37)]
        t0, t1 = FenwickTree0(a), FenwickTree1(a)
        for i in range(len(a)):
            self.assertEqual(t0.t[i], t1.t[i + 1])

    def test_random_operations_against_plain_array(self):
        a = [random.randint(-50, 50) for _ in range(40)]
        t0, t1 = FenwickTree0(a), FenwickTree1(a)
        for _ in range(300):
            i, x = random.randrange(40), random.randint(-50, 50)
            a[i] = x
            t0.set(i, x)
            t1.set(i, x)
            l = random.randrange(40)
            r = random.randrange(l, 40)
            self.assertEqual(t0.range_sum(l, r), sum(a[l:r + 1]))
            self.assertEqual(t1.range_sum(l, r), sum(a[l:r + 1]))


class TestSteps(unittest.TestCase):
    def test_prefix_steps(self):
        for mode in (0, 1):
            steps, summary = make_steps(mode, A, "prefix", 6, 0)
            self.assertEqual(nodes_of(steps), [6, 5, 3])      # позиции узлов одинаковы в обеих индексациях
            self.assertTrue(summary.endswith("= %d" % sum(A[:7])))

    def test_labels_depend_on_indexing(self):
        self.assertIn("T[6] + T[5] + T[3]", make_steps(0, A, "prefix", 6, 0)[1])
        self.assertIn("T[7] + T[6] + T[4]", make_steps(1, A, "prefix", 6, 0)[1])

    def test_range_sum(self):
        steps, summary = make_steps(0, A, "range", 2, 5)
        self.assertTrue(summary.endswith("= %d" % sum(A[2:6])))

    def test_update_changes_only_covering_nodes(self):
        steps, _ = make_steps(0, A, "set", 2, 10)
        self.assertEqual(nodes_of(steps), [2, 3, 7])

    def test_build_gives_final_tree(self):
        steps, _ = make_steps(0, A, "build", 0, 0)
        self.assertEqual(steps[-1]["tree"], [2, 3, 4, 10, 5, 12, 8, 31])

    def test_wrong_parameters(self):
        with self.assertRaises(ValueError):
            make_steps(0, A, "prefix", 99, 0)
        with self.assertRaises(ValueError):
            make_steps(0, A, "range", 5, 2)


class TestInput(unittest.TestCase):
    def test_parse_array(self):
        self.assertEqual(parse_array(" 1 2,3;  -4 "), [1, 2, 3, -4])

    def test_parse_array_errors(self):
        for text in ("", "1 x", "1.5", "10000000", " ".join(["1"] * 65)):
            with self.assertRaises(ValueError):
                parse_array(text)


if __name__ == "__main__":
    unittest.main()
