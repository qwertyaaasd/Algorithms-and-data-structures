"""
Приложение «Дерево Фенвика» на PyQt5.

Файл использует реализации дерева: fenwick_tree_0.py (0-индексация)
и fenwick_tree_1.py (1-индексация).

Как устроена программа:
  1. make_steps()  — выполняет операцию и записывает её по шагам (список шагов).
  2. TreeView      — рисует схему дерева для одного выбранного шага.
  3. MainWindow    — окно: поля ввода, кнопки «вперёд / назад», пояснение, журнал, результат.

Запуск:  python main.py
"""

import random
import sys

from PyQt5.QtCore import QRectF, Qt, QTimer
from PyQt5.QtGui import QBrush, QColor, QFont, QPainter, QPen
from PyQt5.QtWidgets import (QApplication, QComboBox, QGridLayout, QGroupBox, QHBoxLayout,
                             QLabel, QLineEdit, QListWidget, QPushButton, QSpinBox, QVBoxLayout,
                             QWidget)

from fenwick_tree_0 import FenwickTree0
from fenwick_tree_1 import FenwickTree1

MAX_N = 64            # максимальная длина массива
VALUE_LIMIT = 10 ** 6  # максимальное значение элемента по модулю

# Операции: (подпись в списке, код операции, названия двух параметров)
OPERATIONS = [
    ("Построить дерево", "build", (None, None)),
    ("Сумма на префиксе", "prefix", ("r", None)),
    ("Сумма на отрезке", "range", ("l", "r")),
    ("Добавить к элементу", "add", ("k", "delta")),
    ("Установить значение", "set", ("k", "x")),
]

# Цвета подсветки: (активный узел, уже пройденные узлы) для каждой фазы шага
PHASE_COLORS = {
    "r": ("#4a90d9", "#bcd7f2"),       # слагаемые запроса prefix(r) — синий
    "l": ("#f0a030", "#fad9a6"),       # слагаемые запроса prefix(l-1) — оранжевый
    "upd": ("#4caf50", "#c5e6c7"),     # изменяемые узлы — зелёный
    "build": ("#9c6fd0", "#dccbf0"),   # добавление при построении — фиолетовый
    "info": ("#4a90d9", "#bcd7f2"),
}
OTHER_COLOR = "#bcd7f2"   # узлы первого запроса, пока считается второй
RANGE_COLOR = "#fff3b0"   # элементы массива, которые покрывает активный узел
ELEM_COLOR = "#f4a6b0"    # изменяемый элемент массива


# 1. Операция по шагам
# Все узлы дерева мы называем «позиция p» (от 0 до n-1), чтобы не путаться с индексацией:
#   узел с позицией p хранит сумму A[lo..p], где lo = p & (p + 1);
#   его метка (номер, который видит пользователь) равна p при 0-индексации и p + 1 при 1-индексации.
# Структуры для двух индексаций одинаковые, различаются только метки.

def new_step(**kw):
    """Один шаг (кадр визуализации). Незаполненные поля получают значения по умолчанию."""

    step = {
        "phase": "info",    # фаза: влияет на цвет подсветки
        "title": "",        # заголовок шага
        "text": "",         # пояснение
        "rows": None,       # строки таблицы двоичных вычислений
        "node": None,       # позиция активного узла
        "visited": [],      # позиции уже пройденных узлов
        "other": [],        # позиции узлов первого запроса (при сумме на отрезке)
        "lo": None, "hi": None,   # отрезок массива A, который покрывает активный узел
        "elem": None,       # изменяемый элемент массива
        "tree": None,       # значения T на этом шаге
        "arr": None,        # значения A на этом шаге
    }
    step.update(kw)
    return step


def bits_rows(x, mode, n, nxt, up):
    """
    Таблица двоичных вычислений одного перехода по индексу x (x — метка узла).
    up = True для изменения (x -> следующий), False для запроса.
    Подсвечиваются биты, которые меняет переход: нижние биты с номерами от 0 до `high`.
    Возвращает список строк (подпись, значение, двоичная запись, маска подсветки).
    """

    w = n.bit_length() + 1                      # ширина двоичной записи

    def row(label, value, lo_bit, hi_bit):
        if value < 0 and label.endswith("− 1"):   # индекс -1 в двоичном виде не показываем
            return (label, value, None, None)
        digits = format(value & ((1 << w) - 1), f"0{w}b")
        mask = [lo_bit <= w - 1 - i <= hi_bit for i in range(w)]
        return (label, value, digits, mask)

    if mode == 0:
        ones = 0                                  # число подряд идущих единиц в конце x
        while (x >> ones) & 1:
            ones += 1
        lo_bit, hi_bit = 0, ones
        if up:
            return [row("x", x, lo_bit, hi_bit), row("x + 1", x + 1, lo_bit, hi_bit),
                    row("x | (x + 1)", nxt, lo_bit, hi_bit)]
        return [row("x", x, lo_bit, hi_bit), row("x + 1", x + 1, lo_bit, hi_bit),
                row("x & (x + 1)", x & (x + 1), lo_bit, hi_bit),
                row("(x & (x + 1)) − 1", nxt, lo_bit, hi_bit)]
    # 1-индексация: переход связан с младшей единицей x
    low = x & -x
    lo_bit = low.bit_length() - 1
    hi_bit = lo_bit
    if up:
        hi_bit = (nxt & -nxt).bit_length() - 1
    last = row("x + (x & −x)", nxt, lo_bit, hi_bit) if up else row("x − (x & −x)", nxt, lo_bit, hi_bit)
    return [row("x", x, lo_bit, hi_bit), row("−x", -x, lo_bit, hi_bit),
            row("x & −x", low, lo_bit, hi_bit), last]


def next_label(x, mode, up):
    """Метка следующего узла: по формулам из теоретической части."""

    if mode == 0:
        return (x | (x + 1)) if up else (x & (x + 1)) - 1
    return x + (x & -x) if up else x - (x & -x)


def prefix_steps(steps, t, arr, mode, r, phase, name, other):
    """Шаги запроса prefix_sum(r). Возвращает (сумма, список пройденных позиций)."""

    n = len(arr)
    start = f"x = r = {r}" if mode == 0 else f"x = r + 1 = {r + 1}"
    if r < 0:
        text = f"{name}: префикс пуст (r = {r} < 0), цикл не выполняется, сумма равна 0."
    else:
        text = (f"{name}: нужна сумма A[0..{r}]. Начинаем с {start} и на каждом шаге добавляем T[x], "
                "а затем переходим к следующему узлу.")
    steps.append(new_step(phase=phase, title=name, total=0, tree=list(t), arr=list(arr), other=list(other),
                          text=text))
    total, visited = 0, []
    p = r
    while p >= 0:
        x = p + mode                              # метка узла
        lo = p & (p + 1)
        total += t[p]
        visited.append(p)
        nxt = next_label(x, mode, False)
        stop = nxt < mode                         # следующий индекс выходит за границу
        tail = f"Следующий индекс {nxt} — выходит за границу, завершаем." if stop else f"Переходим к x = {nxt}."
        steps.append(new_step(
            phase=phase, title=f"{name}: узел T[{x}]",
            text=f"T[{x}] хранит сумму A[{lo}..{p}] = {t[p]}. Частичная сумма: {total}. {tail}",
            rows=bits_rows(x, mode, n, nxt, False), node=p, visited=list(visited), other=list(other),
            lo=lo, hi=p, tree=list(t), arr=list(arr)))
        p = nxt - mode
    return total, visited


def update_steps(steps, t, arr, mode, k, delta, name):
    """Шаги изменения: прибавить delta ко всем узлам, чей отрезок содержит A[k]. Меняет список t."""

    n = len(arr)
    visited = []
    p = k
    while p < n:
        x = p + mode
        lo = p & (p + 1)
        old = t[p]
        t[p] += delta
        visited.append(p)
        nxt = next_label(x, mode, True)
        stop = nxt - mode >= n
        tail = f"Следующий индекс {nxt} выходит за границу дерева — завершаем." if stop else f"Переходим к x = {nxt}."
        steps.append(new_step(
            phase="upd", title=f"{name}: узел T[{x}]",
            text=f"T[{x}] хранит сумму A[{lo}..{p}], в неё входит A[{k}]. T[{x}]: {old} → {t[p]}. {tail}",
            rows=bits_rows(x, mode, n, nxt, True), node=p, visited=list(visited),
            lo=lo, hi=p, elem=k, tree=list(t), arr=list(arr)))
        p = nxt - mode
    return visited


def check_param(name, value, low, high):
    if not low <= value <= high:
        raise ValueError(f"Параметр {name} должен быть целым числом от {low} до {high}.")


def make_steps(mode, a, code, v1, v2):
    """
    Выполняет операцию над массивом a и возвращает (шаги, итоговая строка).
    mode — индексация (0 или 1); code — код операции; v1, v2 — значения параметров.
    """

    n = len(a)
    tree = FenwickTree0(a) if mode == 0 else FenwickTree1(a)      # готовое дерево из реализации
    t = list(tree.t) if mode == 0 else list(tree.t[1:])           # значения T по позициям
    steps = []

    if code == "build":
        cur = [0] * n                                              # дерево строится из нулей
        steps.append(new_step(title="Построение", tree=list(cur), arr=list(a),
                              text=f"Дерево строится n = {n} вызовами add(i, A[i]) для пустого дерева из нулей. "
                                   "Каждый вызов добавляет A[i] во все узлы, чей отрезок содержит i."))
        for i in range(n):
            visited, p = [], i
            while p < n:
                x = p + mode
                lo = p & (p + 1)
                old = cur[p]
                cur[p] += a[i]
                visited.append(p)
                nxt = next_label(x, mode, True)
                stop = nxt - mode >= n
                tail = "Дальше выхода за границу нет." if stop else f"Переходим к x = {nxt}."
                steps.append(new_step(
                    phase="build", title=f"add({i}, {a[i]}): узел T[{x}]",
                    text=f"A[{i}] = {a[i]} входит в T[{x}] (отрезок A[{lo}..{p}]). T[{x}]: {old} → {cur[p]}. {tail}",
                    rows=bits_rows(x, mode, n, nxt, True), node=p, visited=list(visited),
                    lo=lo, hi=p, elem=i, tree=list(cur), arr=list(a)))
                p = nxt - mode
        assert cur == t
        steps.append(new_step(title="Готово", text="Построение завершено. Массив T показан на схеме.",
                              tree=list(cur), arr=list(a)))
        return steps, f"T = {cur}"

    if code == "prefix":
        check_param("r", v1, 0, n - 1)
        total, vis = prefix_steps(steps, t, a, mode, v1, "r", f"prefix_sum({v1})", [])
        assert total == tree.prefix_sum(v1)
        terms = " + ".join(f"T[{p + mode}]" for p in vis)
        vals = " + ".join(str(t[p]) for p in vis)
        summary = f"prefix_sum({v1}) = {terms} = {vals} = {total}"
        steps.append(new_step(phase="r", title="Результат", text=summary, visited=vis, total=total,
                              tree=list(t), arr=list(a)))
        return steps, summary

    if code == "range":
        check_param("l", v1, 0, n - 1)
        check_param("r", v2, v1, n - 1)
        pr, vr = prefix_steps(steps, t, a, mode, v2, "r", f"prefix_sum({v2})", [])
        pl, vl = prefix_steps(steps, t, a, mode, v1 - 1, "l", f"prefix_sum({v1 - 1})", vr)
        assert pr - pl == tree.range_sum(v1, v2)
        text = f"range_sum({v1}, {v2}) = prefix_sum({v2}) − prefix_sum({v1 - 1}) = {pr} − {pl} = {pr - pl}"
        steps.append(new_step(phase="l", title="Результат", text=text, visited=vl, other=vr,
                              lo=v1, hi=v2, tree=list(t), arr=list(a)))
        return steps, f"range_sum({v1}, {v2}) = {pr} − {pl} = {pr - pl}"

    # add / set: изменение элемента
    check_param("k", v1, 0, n - 1)
    check_param("delta" if code == "add" else "x", v2, -10 ** 9, 10 ** 9)
    if code == "add":
        new, delta = a[v1] + v2, v2
        name = f"add({v1}, {v2})"
        intro = f"К элементу A[{v1}] = {a[v1]} прибавляем delta = {v2}."
    else:
        new, delta = v2, v2 - a[v1]
        name = f"set({v1}, {v2})"
        intro = f"Устанавливаем A[{v1}] = {v2}. Разность delta = {v2} − {a[v1]} = {delta}."
    steps.append(new_step(phase="upd", title=name, elem=v1, tree=list(t), arr=list(a),
                          text=intro + f" Прибавляем delta ко всем узлам, отрезок которых содержит позицию {v1}."))
    visited = update_steps(steps, t, a, mode, v1, delta, name)
    after = list(a)
    after[v1] = new
    check = FenwickTree0(after) if mode == 0 else FenwickTree1(after)
    assert t == (check.t if mode == 0 else check.t[1:])
    steps.append(new_step(phase="upd", title="Готово", visited=visited, elem=v1, tree=list(t), arr=after,
                          text=f"Изменено узлов: {len(visited)}. A[{v1}] теперь равен {new}."))
    return steps, f"{name}: изменено узлов — {len(visited)}"


# 2. Ввод данных

def parse_array(text):
    """Строка «1 2, 3» -> [1, 2, 3]. При неверном вводе бросает ValueError с сообщением для пользователя."""

    parts = text.replace(",", " ").replace(";", " ").split()
    if not parts:
        raise ValueError("Введите хотя бы один элемент массива.")
    if len(parts) > MAX_N:
        raise ValueError(f"Длина массива должна быть от 1 до {MAX_N}.")
    result = []
    for part in parts:
        try:
            value = int(part)
        except ValueError:
            raise ValueError(f"«{part}» не является целым числом.") from None
        if abs(value) > VALUE_LIMIT:
            raise ValueError(f"Элементы массива по модулю не больше {VALUE_LIMIT}.")
        result.append(value)
    return result


# 3. Рисование схемы

class TreeView(QWidget):
    """Область рисования: схема дерева для одного шага."""

    def __init__(self):
        super().__init__()
        self.step = None
        self.mode = 0
        self.setMinimumHeight(260)

    def show_step(self, step, mode):
        self.step, self.mode = step, mode
        self.update()                          # просим Qt перерисовать виджет (вызовет paintEvent)

    def box(self, painter, x, y, w, h, text, color=None, bold=False, white=False):
        """Прямоугольник с подписью по центру (color=None — только подпись)."""

        rect = QRectF(x, y, w, h)
        if color is not None:
            painter.setPen(QPen(QColor("#555555")))
            painter.setBrush(QBrush(QColor(color)))
            painter.drawRect(rect)
        font = QFont("Arial", 8)
        font.setBold(bold)
        painter.setFont(font)
        painter.setPen(QColor("white" if white else "black"))
        painter.drawText(rect, Qt.AlignCenter, text)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("white"))
        st = self.step
        if st is None:
            painter.setPen(QColor("#777777"))
            painter.drawText(self.rect(), Qt.AlignCenter, "Введите массив и нажмите «Выполнить»")
            return

        mode, arr, t = self.mode, st["arr"], st["tree"]
        n = len(arr)
        margin, node_h, cell_h, label_h = 10, 30, 28, 16
        cell = (self.width() - 2 * margin) / n                # ширина одного столбца массива
        active, visited = PHASE_COLORS[st["phase"]]

        # длина отрезка узла p равна p - (p & (p + 1)) + 1; чем длиннее отрезок, тем выше узел
        levels = max((p - (p & (p + 1)) + 1).bit_length() for p in range(n))

        # 1. узлы дерева T: ширина прямоугольника равна длине отрезка
        for p in range(n):
            lo = p & (p + 1)
            length = p - lo + 1
            level = length.bit_length() - 1
            w = length * cell
            color = "#ffffff"
            if p == st["node"]:
                color = active
            elif p in st["visited"]:
                color = visited
            elif p in st["other"]:
                color = OTHER_COLOR
            text = ""
            if w >= 56:
                text = f"T[{p + mode}]={t[p]}"
            elif w >= 18:
                text = str(t[p])
            self.box(painter, margin + lo * cell, margin + (levels - 1 - level) * node_h, w, node_h,
                     text, color, bold=(p == st["node"]), white=(p == st["node"]))

        # 2. элементы исходного массива A
        y_cells = margin + levels * node_h + 8
        for i in range(n):
            color = "#ffffff"
            if st["lo"] is not None and st["lo"] <= i <= st["hi"]:
                color = RANGE_COLOR                           # элемент входит в отрезок активного узла
            if st["elem"] == i:
                color = ELEM_COLOR                            # изменяемый элемент
            self.box(painter, margin + i * cell, y_cells, cell, cell_h,
                     str(arr[i]) if cell >= 18 else "", color)

        # 3. подписи под столбцами: индекс элемента, метка узла и двоичная запись метки
        bits = n.bit_length()
        y = y_cells + cell_h + 2
        rows = [(14, lambda p: str(p)), (14, lambda p: str(p + mode)),
                (40, lambda p: format(p + mode, f"0{bits}b"))]
        for min_width, text_of in rows:
            if cell >= min_width:                             # подпись выводим, только если она помещается
                for p in range(n):
                    self.box(painter, margin + p * cell, y, cell, label_h, text_of(p),
                             bold=(p == st["node"]))
                y += label_h


# 4. Окно

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Дерево Фенвика")
        self.resize(1100, 760)
        self.steps = None        # список шагов текущей операции
        self.index = 0           # номер показываемого шага
        self.mode = 0
        self.summary = ""        # итоговая строка операции
        self.timer = QTimer(self)                 # таймер для воспроизведения
        self.timer.timeout.connect(self.on_tick)
        self.build_ui()
        self.on_operation_changed()

    # построение интерфейса
    def build_ui(self):
        root = QVBoxLayout(self)
        root.addWidget(self.build_input_box())

        self.view = TreeView()
        root.addWidget(self.view, 1)
        root.addLayout(self.build_nav_buttons())

        bottom = QHBoxLayout()
        left = QVBoxLayout()
        self.step_title = QLabel()
        self.step_title.setStyleSheet("font-weight: bold")
        self.step_text = QLabel()
        self.step_text.setWordWrap(True)
        self.bits = QLabel()                       # таблица двоичных вычислений индекса
        self.bits.setTextFormat(Qt.RichText)
        self.tree_line = QLabel()                  # массив T на текущем шаге
        self.tree_line.setWordWrap(True)
        for w in (self.step_title, self.step_text, self.bits, self.tree_line):
            left.addWidget(w)
        left.addStretch(1)
        bottom.addLayout(left, 3)
        self.log = QListWidget()                   # журнал шагов
        self.log.currentRowChanged.connect(self.on_log_clicked)
        bottom.addWidget(self.log, 2)
        root.addLayout(bottom)

        self.result_label = QLabel()               # итог операции
        self.result_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #1b5e20")
        self.result_label.setWordWrap(True)
        root.addWidget(self.result_label)

    def build_input_box(self):
        box = QGroupBox("Ввод данных")
        g = QGridLayout(box)
        self.array_edit = QLineEdit("5 3 8 1 9 2 7 4 6 3 2 8 5 1 4 7")
        self.length_spin = QSpinBox()
        self.length_spin.setRange(1, MAX_N)
        self.length_spin.setValue(16)
        random_btn = QPushButton("Случайный массив")
        random_btn.clicked.connect(self.on_random)
        self.mode_combo = QComboBox()
        self.mode_combo.addItem("с нуля: F(i) = i & (i + 1)", 0)
        self.mode_combo.addItem("с единицы: F(i) = i − (i & −i) + 1", 1)
        self.op_combo = QComboBox()
        for title, code, _ in OPERATIONS:
            self.op_combo.addItem(title, code)
        self.op_combo.currentIndexChanged.connect(self.on_operation_changed)
        self.p1_label, self.p2_label = QLabel(), QLabel()
        self.p1_spin, self.p2_spin = QSpinBox(), QSpinBox()
        for s in (self.p1_spin, self.p2_spin):
            s.setRange(-10 ** 9, 10 ** 9)
        run_btn = QPushButton("Выполнить")
        run_btn.clicked.connect(self.on_run)
        self.error_label = QLabel()
        self.error_label.setStyleSheet("color: #c62828")

        g.addWidget(QLabel("Массив A:"), 0, 0)
        g.addWidget(self.array_edit, 0, 1, 1, 5)
        g.addWidget(QLabel("Длина:"), 0, 6)
        g.addWidget(self.length_spin, 0, 7)
        g.addWidget(random_btn, 0, 8)
        g.addWidget(QLabel("Индексация:"), 1, 0)
        g.addWidget(self.mode_combo, 1, 1, 1, 2)
        g.addWidget(QLabel("Операция:"), 1, 3)
        g.addWidget(self.op_combo, 1, 4)
        g.addWidget(self.p1_label, 1, 5)
        g.addWidget(self.p1_spin, 1, 6)
        g.addWidget(self.p2_label, 1, 7)
        g.addWidget(self.p2_spin, 1, 8)
        g.addWidget(run_btn, 2, 0, 1, 2)
        g.addWidget(self.error_label, 2, 2, 1, 7)
        return box

    def build_nav_buttons(self):
        row = QHBoxLayout()
        self.btn_first = QPushButton("⏮ В начало")
        self.btn_prev = QPushButton("◀ Назад")
        self.btn_play = QPushButton("▶ Воспроизведение")
        self.btn_next = QPushButton("Вперёд ▶")
        self.btn_last = QPushButton("В конец ⏭")
        self.step_label = QLabel("Шаг 0 из 0")
        self.btn_first.clicked.connect(lambda: self.show_step(0))
        self.btn_prev.clicked.connect(lambda: self.show_step(self.index - 1))
        self.btn_next.clicked.connect(lambda: self.show_step(self.index + 1))
        self.btn_last.clicked.connect(lambda: self.show_step(len(self.steps) - 1))
        self.btn_play.clicked.connect(self.on_play)
        for b in (self.btn_first, self.btn_prev, self.btn_play, self.btn_next, self.btn_last):
            row.addWidget(b)
            b.setEnabled(False)
        row.addWidget(self.step_label)
        row.addStretch(1)
        return row

    # обработчики
    def on_random(self):
        values = [random.randint(1, 20) for _ in range(self.length_spin.value())]
        self.array_edit.setText(" ".join(map(str, values)))

    def on_operation_changed(self):
        """Показывает только те поля параметров, которые нужны выбранной операции."""

        names = OPERATIONS[self.op_combo.currentIndex()][2]
        for label, spin, name in ((self.p1_label, self.p1_spin, names[0]),
                                  (self.p2_label, self.p2_spin, names[1])):
            label.setText((name + ":") if name else "")
            label.setVisible(name is not None)
            spin.setVisible(name is not None)

    def on_run(self):
        """Читает ввод, выполняет операцию по шагам и показывает первый шаг."""

        self.timer.stop()
        self.btn_play.setText("▶ Воспроизведение")
        try:
            array = parse_array(self.array_edit.text())
            self.mode = self.mode_combo.currentData()
            steps, summary = make_steps(self.mode, array, self.op_combo.currentData(),
                                        self.p1_spin.value(), self.p2_spin.value())
        except ValueError as e:
            self.error_label.setText(str(e))
            return
        self.error_label.setText("")
        self.steps, self.summary = steps, summary
        self.log.blockSignals(True)
        self.log.clear()
        for i, s in enumerate(steps):
            self.log.addItem(f"{i + 1}. {s['title']}")
        self.log.blockSignals(False)
        for b in (self.btn_first, self.btn_prev, self.btn_play, self.btn_next, self.btn_last):
            b.setEnabled(True)
        self.show_step(0)

    def on_play(self):
        if self.timer.isActive():
            self.timer.stop()
            self.btn_play.setText("▶ Воспроизведение")
        else:
            if self.index == len(self.steps) - 1:
                self.index = 0
            self.btn_play.setText("⏸ Пауза")
            self.timer.start(900)

    def on_tick(self):
        if self.index == len(self.steps) - 1:
            self.on_play()                         # дошли до конца — останавливаем
        else:
            self.show_step(self.index + 1)

    def on_log_clicked(self, row):
        if self.steps is not None and row >= 0:
            self.show_step(row)

    # вывод шага
    def show_step(self, index):
        """Показывает шаг с номером index (номер ограничивается границами списка)."""

        self.index = max(0, min(index, len(self.steps) - 1))
        step = self.steps[self.index]
        last = self.index == len(self.steps) - 1
        self.view.show_step(step, self.mode)
        self.step_label.setText(f"Шаг {self.index + 1} из {len(self.steps)}")
        self.step_title.setText(step["title"])
        self.step_text.setText(step["text"])
        self.bits.setText(self.bits_html(step["rows"]))
        self.tree_line.setText(f"T = {step['tree']}" if step["tree"] is not None else "")
        self.log.blockSignals(True)                # чтобы смена строки не вызвала on_log_clicked
        self.log.setCurrentRow(self.index)
        self.log.blockSignals(False)
        self.btn_first.setEnabled(self.index > 0)
        self.btn_prev.setEnabled(self.index > 0)
        self.btn_next.setEnabled(not last)
        self.btn_last.setEnabled(not last)
        self.result_label.setText(self.summary if last else "")

    @staticmethod
    def bits_html(rows):
        """Таблица двоичных вычислений индекса; изменяемые биты выделены красным."""

        if not rows:
            return ""
        out = ["<table cellspacing='4'>"]
        for label, value, digits, mask in rows:
            text = ""
            if digits is not None:
                for digit, is_changed in zip(digits, mask):      # изменяемые биты — красным
                    text += f"<b style='color:#c62828'>{digit}</b>" if is_changed else digit
            label = label.replace("&", "&amp;")                   # в HTML символ & надо экранировать
            out.append(f"<tr><td>{label}</td><td align='right'>{value}</td>"
                       f"<td style='font-family:monospace'>{text}</td></tr>")
        out.append("</table>")
        return "".join(out)


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()