"""Модульные тесты двумерного дерева Фенвика. Запуск:  python -m unittest discover -s tests -v"""

import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from twodim_fenwick_tree import twodim_fenwick_tree

A = [[1, 2, 3, 4],
     [5, 6, 7, 8],
     [9, 10, 11, 12],
     [13, 14, 15, 16]]


def brute(a, x1, y1, x2, y2):
    """Сумма на прямоугольнике «в лоб»; координаты с единицы."""
    return sum(a[i][j] for i in range(x1 - 1, x2) for j in range(y1 - 1, y2))


class TestTwoDim(unittest.TestCase):
    def test_prefix_sum_example(self):
        f = twodim_fenwick_tree(A)
        self.assertEqual(f.prefix_sum(2, 3), 1 + 2 + 3 + 5 + 6 + 7)
        self.assertEqual(f.prefix_sum(4, 4), sum(map(sum, A)))
        self.assertEqual(f.prefix_sum(0, 3), 0)

    def test_range_sum_example(self):
        f = twodim_fenwick_tree(A)
        self.assertEqual(f.range_sum(2, 2, 3, 4), 6 + 7 + 8 + 10 + 11 + 12)
        self.assertEqual(f.range_sum(3, 3, 3, 3), 11)

    def test_add_updates_sums(self):
        f = twodim_fenwick_tree(A)
        before = f.range_sum(2, 2, 3, 4)
        f.add(2, 3, 10)
        self.assertEqual(f.range_sum(2, 2, 3, 4), before + 10)
        self.assertEqual(f.range_sum(1, 1, 1, 4), 10)      # первая строка не затронута

    def test_non_square_matrix(self):
        a = [[random.randint(-9, 9) for _ in range(7)] for _ in range(3)]
        f = twodim_fenwick_tree(a)
        self.assertEqual(f.range_sum(1, 1, 3, 7), sum(map(sum, a)))

    def test_random_against_brute_force(self):
        n, m = 9, 13
        a = [[random.randint(-50, 50) for _ in range(m)] for _ in range(n)]
        f = twodim_fenwick_tree(a)
        for _ in range(300):
            x, y, d = random.randint(1, n), random.randint(1, m), random.randint(-20, 20)
            a[x - 1][y - 1] += d
            f.add(x, y, d)
            x1, x2 = sorted((random.randint(1, n), random.randint(1, n)))
            y1, y2 = sorted((random.randint(1, m), random.randint(1, m)))
            self.assertEqual(f.range_sum(x1, y1, x2, y2), brute(a, x1, y1, x2, y2))

    def test_get_tree_returns_copy(self):
        f = twodim_fenwick_tree(A)
        copy = f.get_tree()
        copy[1][1] = 10 ** 9
        self.assertNotEqual(f.t[1][1], 10 ** 9)


if __name__ == "__main__":
    unittest.main()
