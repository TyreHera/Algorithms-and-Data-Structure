import re
import sys

try:
    from PyQt6.QtCore import Qt, QEasingCurve, QPointF, QRectF, QTimer, QVariantAnimation, pyqtSignal
    from PyQt6.QtGui import QBrush, QColor, QFont, QFontMetricsF, QPainter, QPen
    from PyQt6.QtWidgets import (QApplication, QHBoxLayout, QLabel, QLineEdit, QMessageBox,
                                 QPushButton, QSizePolicy, QSlider, QVBoxLayout, QWidget)
except ImportError:
    from PyQt5.QtCore import Qt, QEasingCurve, QPointF, QRectF, QTimer, QVariantAnimation, pyqtSignal
    from PyQt5.QtGui import QBrush, QColor, QFont, QFontMetricsF, QPainter, QPen
    from PyQt5.QtWidgets import (QApplication, QHBoxLayout, QLabel, QLineEdit, QMessageBox,
                                 QPushButton, QSizePolicy, QSlider, QVBoxLayout, QWidget)

from RedBlackTree import RedBlackTree, Node

RED, BLACK = "RED", "BLACK"
LIMIT = 50
MAX_ABS = 999999

class Frame:
    __slots__ = ("text", "kind", "root", "nodes", "roles", "edges", "count", "_scene")

    def __init__(self, text, kind, root, nodes, roles, edges, count):
        self.text = text
        self.kind = kind
        self.root = root
        self.nodes = nodes
        self.roles = roles
        self.edges = edges
        self.count = count
        self._scene = None

    def scene(self):
        if self._scene is None:
            self._scene = Scene(self)
        return self._scene

class TracedRedBlackTree(RedBlackTree):

    def __init__(self):
        super().__init__()
        self.size = 0
        self.recording = False
        self.frames = []
        self._next_uid = 0

    def _uid(self, node):
        uid = getattr(node, "uid", None)
        if uid is None:
            self._next_uid += 1
            uid = node.uid = self._next_uid
        return uid

    def _leaf(self, parent, side):
        return ("nil", parent, side)

    def _ref(self, node, parent, side):
        return node if node is not self.NIL else ("nil", parent, side)

    def _xref(self, node):
        if node is not self.NIL:
            return node
        p = node.parent
        if p is None:
            return ("nil", None, None)
        return ("nil", p, "L" if p.left is node else "R")

    def _cname(self, node):
        return "красный" if node.color == RED else "чёрный"

    def _snap(self, text, hl=(), path=(), kind="hl"):
        if not self.recording:
            return
        NIL = self.NIL
        order = []

        def walk(n):
            if n is not NIL:
                walk(n.left)
                order.append(n)
                walk(n.right)

        walk(self.root)
        uids = [self._uid(n) for n in order]
        count = len(order)
        leaf_idx = [0]
        nodes, leaf_at = {}, {}

        def build(n, parent_uid, side):
            if n is NIL:
                j = leaf_idx[0]
                leaf_idx[0] += 1

                key = ("nil", uids[j - 1] if j > 0 else 0, uids[j] if j < count else 0)
                leaf_at[(parent_uid, side)] = key
                return key
            u = self._uid(n)
            left = build(n.left, u, "L")
            right = build(n.right, u, "R")
            nodes[u] = (n.data, n.color, left, right)
            return u

        root = build(self.root, None, None)

        def key_of(target):
            if isinstance(target, tuple):
                _, p, side = target
                if p is None:
                    return leaf_at.get((None, None))
                return leaf_at.get((self._uid(p), side))
            u = getattr(target, "uid", None)
            return u if u in nodes else None

        roles = {}
        for target, role in hl:
            k = key_of(target)
            if k is not None:
                roles[k] = role
        edges = set()
        for target in path:
            k = key_of(target)
            if k is not None:
                edges.add(k)
        self.frames.append(Frame(text, kind, root, nodes, roles, edges, count))

    def static_frame(self, text=""):
        old_rec, old_frames = self.recording, self.frames
        self.recording, self.frames = True, []
        self._snap(text, kind="move")
        frame = self.frames[0]
        self.recording, self.frames = old_rec, old_frames
        return frame

    def _search(self, data, goal):
        node, passed = self.root, []
        parent = side = None
        while node is not self.NIL:
            if node.data == data:
                return node, passed, parent, side
            left = data < node.data
            nxt = node.left if left else node.right
            s = "L" if left else "R"
            self._snap(
                f"{goal}: сравниваем {data} с {node.data} – {data} {'<' if left else '>'} {node.data}, "
                f"идём {'влево' if left else 'вправо'}",
                hl=[(p, "path") for p in passed] + [(node, "compare")],
                path=passed + [node, self._ref(nxt, node, s)], kind="hl")
            passed.append(node)
            parent, side = node, s
            node = nxt
        return node, passed, parent, side

    def find(self, data):
        if self.root is self.NIL:
            self._snap(f"Дерево пусто – числа {data} в нём нет",
                       hl=[(self._leaf(None, None), "notfound")], kind="info")
            return False
        node, passed, parent, side = self._search(data, f"Поиск {data}")
        if node is self.NIL:
            leaf = self._leaf(parent, side)
            self._snap(f"Дошли до листа NIL – числа {data} в дереве нет",
                       hl=[(p, "path") for p in passed] + [(leaf, "notfound")],
                       path=passed + [leaf], kind="info")
            return False
        self._snap(f"{data} = {node.data}: число найдено!",
                   hl=[(p, "path") for p in passed] + [(node, "found")],
                   path=passed + [node], kind="info")
        return True

    def insert(self, data):
        new_node = Node(data)
        new_node.left = self.NIL
        new_node.right = self.NIL
        self.size += 1
        if self.root == self.NIL:
            self._snap(f"Дерево пусто: число {data} станет корнем",
                       hl=[(self._leaf(None, None), "target")], kind="info")
            self.root = new_node
            self._snap("Новый узел всегда добавляется красным", hl=[(new_node, "new")], kind="move")
            self.root.color = BLACK
            self._snap("Корень должен быть чёрным – перекрашиваем", hl=[(new_node, "new")], kind="color")
            self._snap(f"Вставка {data} завершена", kind="info")
            return
        node = self.root
        y = None
        passed = []
        while node != self.NIL:
            y = node
            left = data < node.data
            nxt = node.left if left else node.right
            self._snap(
                f"Вставка {data}: сравниваем с {node.data} – {data} {'<' if left else '≥'} {node.data}, "
                f"идём {'влево' if left else 'вправо'}",
                hl=[(p, "path") for p in passed] + [(node, "compare")],
                path=passed + [node, self._ref(nxt, node, "L" if left else "R")], kind="hl")
            passed.append(node)
            node = nxt
        new_node.parent = y
        to_left = data < y.data
        side = "L" if to_left else "R"
        leaf = self._leaf(y, side)
        self._snap(
            f"Нашли место: {'левый' if to_left else 'правый'} потомок узла {y.data} – это NIL-лист. Вставим сюда {data}",
            hl=[(p, "path") for p in passed[:-1]] + [(y, "compare"), (leaf, "target")],
            path=passed + [leaf], kind="info")
        if to_left:
            y.left = new_node
        else:
            y.right = new_node
        self._snap(f"Новый узел {data} вставлен как красный лист (у него два чёрных NIL-листа)",
                   hl=[(new_node, "new")], kind="move")

        if y.color == RED:
            self.fix_insert(new_node)
        else:
            self._snap(f"Отец ({y.data}) чёрный – правила не нарушены, балансировка не нужна",
                       hl=[(new_node, "new"), (y, "father")], kind="info")
        self._snap(f"Вставка {data} завершена", kind="info")

    def fix_insert(self, node):
        while node.parent.color == RED:
            father = node.parent
            grandpa = father.parent
            father_left = grandpa.left == father
            uncle = grandpa.right if father_left else grandpa.left
            uncle_ref = self._ref(uncle, grandpa, "R" if father_left else "L")
            roles = [(node, "x"), (father, "father"), (grandpa, "grandpa"), (uncle_ref, "uncle")]
            if uncle.color == RED:
                self._snap(
                    f"Отец ({father.data}) и дядя ({uncle.data}) красные – случай 1: красим отца и дядю "
                    f"в чёрный, а деда ({grandpa.data}) в красный", roles, kind="info")
                grandpa.color = RED
                father.color = BLACK
                uncle.color = BLACK
                self._snap("Перекраска выполнена: «красный конфликт» поднялся на уровень выше",
                           roles, kind="color")
                node = grandpa
                if node == self.root:
                    self._snap(f"Узел {node.data} – корень, подниматься выше некуда",
                               [(node, "x")], kind="info")
                elif node.parent.color == BLACK:
                    self._snap(f"Отец узла {node.data} чёрный – двух красных подряд больше нет",
                               [(node, "x"), (node.parent, "father")], kind="info")
                else:
                    self._snap(f"Отец узла {node.data} тоже красный – продолжаем проверку с узла {node.data}",
                               [(node, "x"), (node.parent, "father")], kind="info")
            else:
                straight = (father.left == node) if father_left else (father.right == node)
                d_big = "вправо" if father_left else "влево"
                d_small = "влево" if father_left else "вправо"
                if straight:
                    self._snap(
                        f"Дядя чёрный, узел {node.data}, отец {father.data} и дед {grandpa.data} стоят «в линию» – "
                        f"случай 3: поворот {d_big} вокруг деда, затем перекраска", roles, kind="info")
                    self._rotate(grandpa, d_big)
                    father.color = BLACK
                    grandpa.color = RED
                    self._snap(f"Отец {father.data} стал чёрным, дед {grandpa.data} – красным",
                               [(father, "father"), (grandpa, "grandpa")], kind="color")
                else:
                    self._snap(
                        f"Дядя чёрный, узел {node.data} и отец {father.data} образуют «излом» – случай 2: "
                        f"сначала поворот {d_small} вокруг отца, затем {d_big} вокруг деда", roles, kind="info")
                    self._rotate(father, d_small)
                    self._rotate(grandpa, d_big)
                    node.color = BLACK
                    grandpa.color = RED
                    self._snap(f"Узел {node.data} стал чёрным, бывший дед {grandpa.data} – красным",
                               [(node, "x"), (grandpa, "grandpa")], kind="color")
                break
            if node == self.root:
                break
        if self.root.color == RED:
            self._snap(f"Корень ({self.root.data}) оказался красным – красим его в чёрный",
                       [(self.root, "x")], kind="info")
            self.root.color = BLACK
            self._snap("Корень стал чёрным", [(self.root, "x")], kind="color")
        self.root.color = BLACK

    def _rotate(self, x, direction):
        if direction == "влево":
            self.left_rotate(x)
        else:
            self.right_rotate(x)

    def left_rotate(self, x):
        y = x.right
        mid = y.left
        roles = [(x, "down"), (y, "up")] + ([(mid, "mid")] if mid is not self.NIL else [])
        extra = f"; поддерево {mid.data} переходит к узлу {x.data}" if mid is not self.NIL else ""
        self._snap(f"Левый поворот вокруг {x.data}: узел {y.data} поднимается, {x.data} опускается "
                   f"и становится его левым потомком{extra}", roles, kind="info")
        super().left_rotate(x)
        self._snap("Левый поворот выполнен", roles, kind="move")

    def right_rotate(self, x):
        y = x.left
        mid = y.right
        roles = [(x, "down"), (y, "up")] + ([(mid, "mid")] if mid is not self.NIL else [])
        extra = f"; поддерево {mid.data} переходит к узлу {x.data}" if mid is not self.NIL else ""
        self._snap(f"Правый поворот вокруг {x.data}: узел {y.data} поднимается, {x.data} опускается "
                   f"и становится его правым потомком{extra}", roles, kind="info")
        super().right_rotate(x)
        self._snap("Правый поворот выполнен", roles, kind="move")

    def delete(self, data):
        if self.root is self.NIL:
            self._snap(f"Дерево пусто – удалять нечего",
                       hl=[(self._leaf(None, None), "notfound")], kind="info")
            return False
        node, passed, parent, side = self._search(data, f"Удаление {data}")
        if node is self.NIL:
            leaf = self._leaf(parent, side)
            self._snap(f"Дошли до листа NIL – числа {data} в дереве нет, удалять нечего",
                       hl=[(p, "path") for p in passed] + [(leaf, "notfound")],
                       path=passed + [leaf], kind="info")
            return False
        self.size -= 1
        self._snap(f"Найден узел {node.data} ({self._cname(node)}) – удаляем его",
                   hl=[(p, "path") for p in passed] + [(node, "delete")],
                   path=passed + [node], kind="info")

        original_color = node.color
        balance = self.NIL
        if node.left == self.NIL or node.right == self.NIL:
            only_right = node.left == self.NIL
            balance = node.right if only_right else node.left
            b_side = "R" if only_right else "L"
            fa = node.parent
            fa_side = None if fa is None else ("L" if fa.left is node else "R")
            self._snap(
                f"У узла {node.data} нет {'левого' if only_right else 'правого'} потомка – "
                f"заменяем узел его {'правым' if only_right else 'левым'} потомком",
                hl=[(node, "delete"), (self._ref(balance, node, b_side), "repl")], kind="info")
            self.transplant(node, balance)
            role = "x" if original_color == BLACK else "repl"
            self._snap(f"Узел {node.data} удалён, его место занял потомок",
                       hl=[(self._ref(balance, fa, fa_side), role)], kind="move")
            b_par, b_side = fa, fa_side
        else:
            max_node = node.left
            trail = [node, max_node]
            self._snap(f"У узла {node.data} два потомка – ищем предшественника: самый правый узел левого поддерева",
                       hl=[(node, "delete"), (max_node, "compare")], path=trail, kind="info")
            while max_node.right != self.NIL:
                max_node = max_node.right
                trail.append(max_node)
                self._snap(f"Идём вправо: {max_node.data}",
                           hl=[(node, "delete")] + [(t, "path") for t in trail[1:-1]] + [(max_node, "compare")],
                           path=trail, kind="hl")
            self._snap(f"Правого потомка нет – предшественник найден: {max_node.data}",
                       hl=[(node, "delete")] + [(t, "path") for t in trail[1:-1]] + [(max_node, "repl")],
                       path=trail, kind="info")
            original_color = max_node.color
            balance = max_node.left
            if node.left == max_node:
                b_par, b_side = max_node, "L"
                balance.parent = max_node
            else:
                b_par, b_side = max_node.parent, "R"
                self.transplant(max_node, max_node.left)
                max_node.left = node.left
                max_node.left.parent = max_node
            self.transplant(node, max_node)
            max_node.right = node.right
            max_node.right.parent = max_node
            hl = [(max_node, "repl")]
            if original_color == BLACK:
                hl.append((self._ref(balance, b_par, b_side), "x"))
            self._snap(f"Предшественник {max_node.data} занимает место удалённого узла {node.data}",
                       hl=hl, kind="move")
            if max_node.color != node.color:
                max_node.color = node.color
                self._snap(f"{max_node.data} получает цвет удалённого узла ({self._cname(max_node)})",
                           hl=hl, kind="color")
            else:
                max_node.color = node.color

        if original_color == BLACK:
            self._snap("Удалён чёрный узел: на этом пути стало на один чёрный меньше. "
                       "Считаем, что x «дважды чёрный», и запускаем балансировку",
                       hl=[(self._ref(balance, b_par, b_side), "x")], kind="info")
            self.fix_delete(balance)
        else:
            self._snap("Удалён красный узел – чёрная высота не изменилась, балансировка не нужна", kind="info")
        self._snap(f"Удаление {data} завершено", kind="info")
        return True

    def fix_delete(self, node):
        while node != self.root and node.color == BLACK:
            father = node.parent
            on_left = father.left == node
            brother = father.right if on_left else father.left
            d_father = "влево" if on_left else "вправо"
            d_brother = "вправо" if on_left else "влево"

            def near(b):
                return b.left if on_left else b.right

            def far(b):
                return b.right if on_left else b.left

            def base():
                return [(self._xref(node), "x"), (father, "father"), (brother, "brother")]

            def with_nephews():
                return base() + [(self._ref(near(brother), brother, "L" if on_left else "R"), "near"),
                                 (self._ref(far(brother), brother, "R" if on_left else "L"), "far")]

            self._snap(f"Балансировка: x «дважды чёрный». Брат x – {brother.data} ({self._cname(brother)})",
                       base(), kind="info")
            if brother.color == RED:
                self._snap(f"Случай 1: брат красный – красим брата в чёрный, отца в красный и делаем поворот "
                           f"{d_father} вокруг отца ({father.data}); у x появится чёрный брат", base(), kind="info")
                brother.color = BLACK
                father.color = RED
                self._snap("Брат стал чёрным, отец – красным", base(), kind="color")
                self._rotate(father, d_father)
                brother = father.right if on_left else father.left
                self._snap(f"Теперь у x чёрный брат – {brother.data}; разбираем дальше", base(), kind="info")
            if near(brother).color == BLACK and far(brother).color == BLACK:
                self._snap("Случай 2: брат и оба его потомка чёрные – красим брата в красный, "
                           "а «лишний чёрный» передаём отцу", with_nephews(), kind="info")
                brother.color = RED
                self._snap(f"Брат {brother.data} стал красным", with_nephews(), kind="color")
                node = father
                tail = " Он красный – просто покрасим его в чёрный." if node.color == RED else ""
                self._snap(f"x теперь – отец ({node.data}).{tail}", [(node, "x")], kind="info")
            else:
                if far(brother).color == BLACK:
                    self._snap(f"Случай 3: брат чёрный, дальний потомок чёрный, ближний красный – красим брата "
                               f"в красный, ближнего в чёрный и делаем поворот {d_brother} вокруг брата",
                               with_nephews(), kind="info")
                    brother.color = RED
                    near(brother).color = BLACK
                    self._snap("Брат стал красным, его ближний потомок – чёрным", with_nephews(), kind="color")
                    self._rotate(brother, d_brother)
                    brother = father.right if on_left else father.left
                self._snap(f"Случай 4: брат чёрный, дальний потомок красный – брат берёт цвет отца, отец и дальний "
                           f"потомок становятся чёрными, затем поворот {d_father} вокруг отца",
                           with_nephews(), kind="info")
                brother.color = father.color
                father.color = BLACK
                far(brother).color = BLACK
                self._snap("Перекраска выполнена", with_nephews(), kind="color")
                self._rotate(father, d_father)
                node = self.root
        if node.color == RED:
            self._snap(f"x ({node.data}) красный – просто красим его в чёрный: «лишний чёрный» поглощён",
                       [(node, "x")], kind="info")
            node.color = BLACK
            self._snap("x стал чёрным – баланс чёрной высоты восстановлен", [(node, "x")], kind="color")
        else:
            node.color = BLACK
            self._snap("«Лишний чёрный» отброшен – баланс чёрной высоты восстановлен", kind="info")

PITCH = 36.0
LEVEL = 76.0
R = 25.0
LEAF = 10.0
TOP = 56.0

RED_RGB = (224, 49, 49)
BLACK_RGB = (33, 37, 41)
EDGE_RGB = (150, 156, 166)
EDGE_HL_RGB = (245, 159, 0)

ROLES = {
    "compare":  ((255, 212, 59),  None),
    "path":     ((255, 240, 179), None),
    "found":    ((105, 219, 124), "найден"),
    "notfound": ((255, 135, 135), "нет в дереве"),
    "target":   ((102, 217, 232), "сюда"),
    "new":      ((102, 217, 232), "новый"),
    "delete":   ((255, 169, 77),  "удаляем"),
    "repl":     ((116, 192, 252), "замена"),
    "x":        ((229, 153, 247), "x"),
    "father":   ((255, 216, 168), "отец"),
    "uncle":    ((208, 191, 255), "дядя"),
    "grandpa":  ((178, 242, 187), "дед"),
    "brother":  ((208, 191, 255), "брат"),
    "near":     ((197, 246, 250), "ближний"),
    "far":      ((255, 205, 220), "дальний"),
    "down":     ((255, 216, 168), "вниз"),
    "up":       ((178, 242, 187), "вверх"),
    "mid":      ((229, 219, 255), "переезжает"),
}
HALO_ALPHA = {"path": 0.0, "compare": 0.75}

TIMING = {
    "hl":    (380, 380),
    "info":  (420, 520),
    "color": (700, 420),
    "move":  (1000, 480),
}

def lerp(a, b, t):
    return a + (b - a) * t

def lerp_rgb(a, b, t):
    return (lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t))

def tint(rgb, k):
    return tuple(c + (255 - c) * k for c in rgb)

class Scene:

    def __init__(self, frame=None):
        self.items = {}
        self.edges = {}
        self.parent = {}
        self.width = 0.0
        self.depth = 0
        if frame is None:
            return
        pos = {}
        counter = [0]

        def rec(key, d):
            if isinstance(key, tuple):
                x = float(counter[0])
                counter[0] += 1
                pos[key] = (x, d)
                return x
            _, _, left, right = frame.nodes[key]
            lx = rec(left, d + 1)
            rx = rec(right, d + 1)
            x = (lx + rx) / 2.0
            pos[key] = (x, d)
            for child in (left, right):
                self.parent[child] = key
                self.edges[(key, child)] = 1.0 if child in frame.edges else 0.0
            return x

        rec(frame.root, 0)
        for key, (ux, d) in pos.items():
            leaf = isinstance(key, tuple)
            role = frame.roles.get(key)
            role_rgb, tag = ROLES[role] if role else (None, None)
            if leaf:
                text, ring = "", BLACK_RGB
                fill = role_rgb if role else BLACK_RGB
            else:
                data, color, _, _ = frame.nodes[key]
                text = str(data)
                ring = RED_RGB if color == RED else BLACK_RGB
                fill = role_rgb if role else tint(ring, 0.88)
            self.items[key] = {
                "x": ux * PITCH, "y": d * LEVEL, "leaf": leaf, "text": text,
                "ring": ring, "fill": fill,
                "ha": HALO_ALPHA.get(role, 0.5) if role else 0.0,
                "hrgb": role_rgb or (255, 255, 255),
                "tag": tag, "trgb": role_rgb or (255, 255, 255),
            }
            self.depth = max(self.depth, d)
        self.width = max(0.0, (counter[0] - 1) * PITCH)

    def has_nodes(self):
        return any(not it["leaf"] for it in self.items.values())

def _spawn_point(key, a, b):
    k = b.parent.get(key)
    while k is not None:
        if k in a.items:
            return a.items[k]["x"], a.items[k]["y"]
        k = b.parent.get(k)
    it = b.items[key]
    return it["x"], it["y"]

def blend(a, b, t, vw, vh):
    width = lerp(a.width, b.width, t)
    depth = lerp(a.depth, b.depth, t)
    sc_x = (vw - 48.0) / (width + 2 * R + 24.0)
    sc_y = (vh - TOP - 44.0) / (depth * LEVEL + R)
    sc = max(0.3, min(1.0, sc_x, sc_y))
    ox = vw / 2.0 - width * sc / 2.0

    cur = {}
    for key in list(b.items) + [k for k in a.items if k not in b.items]:
        ia, ib = a.items.get(key), b.items.get(key)
        a_, b_ = ia or ib, ib or ia
        if ia is not None and ib is not None:
            x, y, s, al = lerp(ia["x"], ib["x"], t), lerp(ia["y"], ib["y"], t), 1.0, 1.0
        elif ib is not None:
            sx, sy = _spawn_point(key, a, b)
            x, y, s, al = lerp(sx, ib["x"], t), lerp(sy, ib["y"], t), lerp(0.3, 1.0, t), t
        else:
            x, y, s, al = ia["x"], ia["y"], lerp(1.0, 0.3, t), 1.0 - t
        if a_["ha"] == 0:
            hrgb = b_["hrgb"]
        elif b_["ha"] == 0:
            hrgb = a_["hrgb"]
        else:
            hrgb = lerp_rgb(a_["hrgb"], b_["hrgb"], t)
        if a_["tag"] == b_["tag"]:
            tags = [(a_["tag"], b_["trgb"], 1.0)] if a_["tag"] else []
        else:
            tags = []
            if a_["tag"]:
                tags.append((a_["tag"], a_["trgb"], 1.0 - t))
            if b_["tag"]:
                tags.append((b_["tag"], b_["trgb"], t))
        cur[key] = {
            "x": ox + x * sc, "y": TOP + y * sc, "s": s, "al": al, "leaf": b_["leaf"], "text": b_["text"],
            "ring": lerp_rgb(a_["ring"], b_["ring"], t), "fill": lerp_rgb(a_["fill"], b_["fill"], t),
            "ha": lerp(a_["ha"], b_["ha"], t), "hrgb": hrgb, "tags": tags,
        }

    prims = []

    for e in list(b.edges) + [e for e in a.edges if e not in b.edges]:
        ea, eb = a.edges.get(e), b.edges.get(e)
        if ea is not None and eb is not None:
            al, h = 1.0, lerp(ea, eb, t)
        elif eb is not None:
            al, h = t, eb
        else:
            al, h = 1.0 - t, ea
        if al <= 0.01:
            continue
        p, c = cur[e[0]], cur[e[1]]
        prims.append(("edge", p["x"], p["y"], c["x"], c["y"], (1.8 + 2.6 * h) * sc,
                      lerp_rgb(EDGE_RGB, EDGE_HL_RGB, h), al * min(p["al"], c["al"]) ** 0.5))

    for it in cur.values():
        if it["ha"] > 0.01 and it["al"] > 0.01:
            r = ((LEAF + 5.0) if it["leaf"] else (R + 7.0)) * sc * it["s"]
            prims.append(("halo", it["x"], it["y"], r, it["hrgb"], 0.42 * it["ha"] * it["al"]))

    for it in cur.values():
        if it["al"] <= 0.01:
            continue
        if it["leaf"]:
            prims.append(("leaf", it["x"], it["y"], LEAF * sc * it["s"], it["fill"], it["al"]))
        else:
            r = R * sc * it["s"]
            n = max(1, len(it["text"]))
            fpx = min(20.5 * sc * it["s"], (2 * r * 0.84) / (0.6 * n))
            prims.append(("node", it["x"], it["y"], r, 3.2 * sc * it["s"], it["ring"], it["fill"],
                          it["al"], it["text"], fpx, it["ring"]))

    for it in cur.values():
        for text, rgb, tal in it["tags"]:
            al = tal * it["al"]
            if al <= 0.02:
                continue
            if it["leaf"]:
                ty = it["y"] + LEAF * sc * it["s"] + 13.0
            else:
                ty = it["y"] - R * sc * it["s"] - 13.0
            prims.append(("tag", it["x"], ty, text, rgb, al, max(9.0, 11.0 * sc)))
    return prims

def _qc(rgb, alpha=1.0):
    a = max(0.0, min(1.0, alpha))
    return QColor(int(round(rgb[0])), int(round(rgb[1])), int(round(rgb[2])), int(round(a * 255)))

class TreeCanvas(QWidget):
    message = pyqtSignal(str)
    step = pyqtSignal(int, int)
    finished = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(380)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.speed = 1.4
        self._prev = Scene()
        self._next = Scene()
        self._t = 1.0
        self._frames = []
        self._i = -1
        self._playing = False
        self._anim_running = False
        self._hold_ms = 0
        self._placeholder = None

        self._anim = QVariantAnimation(self)
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(1.0)
        self._anim.setEasingCurve(QEasingCurve(QEasingCurve.Type.InOutCubic))
        self._anim.valueChanged.connect(self._on_value)
        self._anim.finished.connect(self._on_anim_finished)

        self._hold = QTimer(self)
        self._hold.setSingleShot(True)
        self._hold.timeout.connect(self._advance)

    def is_playing(self):
        return self._playing

    def set_frame(self, frame):
        self._halt()
        self._placeholder = None
        self._next = self._prev = frame.scene()
        self._t = 1.0
        self.update()

    def show_placeholder(self, count):
        self._halt()
        self._placeholder = count
        self.update()

    def play(self, frames, from_empty=False):
        self._halt()
        self._placeholder = None
        if from_empty:
            self._next = Scene()
        self._frames = frames
        self._i = -1
        self._playing = True
        self._advance()

    def skip(self, *_):
        if not self._playing:
            return
        self._halt()
        last = self._frames[-1]
        self._next = self._prev = last.scene()
        self._t = 1.0
        self.message.emit(last.text)
        self.step.emit(len(self._frames), len(self._frames))
        self._playing = False
        self.update()
        self.finished.emit()

    def _halt(self):
        self._anim_running = False
        self._anim.stop()
        self._hold.stop()
        self._playing = False

    def _advance(self):
        self._i += 1
        if self._i >= len(self._frames):
            self._playing = False
            self.update()
            self.finished.emit()
            return
        frame = self._frames[self._i]
        self._prev = self._next
        self._next = frame.scene()
        self.message.emit(frame.text)
        self.step.emit(self._i + 1, len(self._frames))
        trans, hold = TIMING[frame.kind]
        self._hold_ms = hold + min(len(frame.text), 160) * 5
        self._t = 0.0
        self._anim_running = False
        self._anim.stop()
        self._anim.setDuration(max(1, int(trans / self.speed)))
        self._anim_running = True
        self._anim.start()

    def _on_value(self, value):
        self._t = float(value)
        self.update()

    def _on_anim_finished(self):
        if not self._anim_running:
            return
        self._anim_running = False
        self._t = 1.0
        self.update()
        if self._i >= len(self._frames) - 1:
            self._advance()
        else:
            self._hold.start(max(1, int(self._hold_ms / self.speed)))

    def paintEvent(self, event):
        p = QPainter(self)
        try:
            p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
            w, h = self.width(), self.height()
            p.setPen(QPen(_qc((206, 212, 218)), 1))
            p.setBrush(QBrush(_qc((251, 252, 254))))
            p.drawRoundedRect(QRectF(0.5, 0.5, w - 1.0, h - 1.0), 10.0, 10.0)

            if self._placeholder is not None:
                self._draw_center_text(
                    p, w, h, [f"В дереве {self._placeholder} элементов – это больше {LIMIT}.",
                              "Визуализация отключена. Удалите лишние элементы, и дерево появится снова."])
                return
            for prim in blend(self._prev, self._next, self._t, w, h):
                self._draw(p, prim)
            if not self._playing and not self._next.has_nodes():
                self._draw_center_text(p, w, h, ["Дерево пусто", "Введите число и нажмите «Вставить»"],
                                       offset=70)
        finally:
            p.end()

    def _draw_center_text(self, p, w, h, lines, offset=0):
        font = QFont()
        font.setPixelSize(20)
        p.setFont(font)
        p.setPen(QPen(_qc((134, 142, 150))))
        fm = QFontMetricsF(font)
        y = h / 2.0 + offset - 12 * (len(lines) - 1)
        for line in lines:
            p.drawText(QPointF((w - fm.horizontalAdvance(line)) / 2.0, y), line)
            y += 26

    def _draw(self, p, prim):
        kind = prim[0]
        if kind == "edge":
            _, x1, y1, x2, y2, width, rgb, al = prim
            pen = QPen(_qc(rgb, al), width)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            p.setPen(pen)
            p.drawLine(QPointF(x1, y1), QPointF(x2, y2))
        elif kind == "halo":
            _, x, y, r, rgb, al = prim
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QBrush(_qc(rgb, al)))
            p.drawEllipse(QPointF(x, y), r, r)
        elif kind == "leaf":
            _, x, y, half, fill, al = prim
            p.setPen(QPen(_qc(BLACK_RGB, al), 1.5))
            p.setBrush(QBrush(_qc(fill, al)))
            p.drawRoundedRect(QRectF(x - half, y - half, 2 * half, 2 * half), 2.0, 2.0)
        elif kind == "node":
            _, x, y, r, ring_w, ring, fill, al, text, fpx, trgb = prim
            p.setPen(QPen(_qc(ring, al), ring_w))
            p.setBrush(QBrush(_qc(fill, al)))
            p.drawEllipse(QPointF(x, y), r, r)
            font = QFont()
            font.setPixelSize(max(5, int(fpx)))
            font.setBold(True)
            p.setFont(font)
            p.setPen(QPen(_qc(trgb, al)))
            fm = QFontMetricsF(font)
            p.drawText(QPointF(x - fm.horizontalAdvance(text) / 2.0, y + max(5, int(fpx)) * 0.36), text)
        elif kind == "tag":
            _, x, y, text, rgb, al, fpx = prim
            font = QFont()
            font.setPixelSize(int(fpx*1.5))
            p.setFont(font)
            fm = QFontMetricsF(font)
            tw = fm.horizontalAdvance(text)
            bw, bh = tw + 12.0, int(fpx) + 7.0
            p.setPen(QPen(_qc(tuple(c * 0.72 for c in rgb), al), 1.2))
            p.setBrush(QBrush(_qc(tint(rgb, 0.35), al * 0.95)))
            p.drawRoundedRect(QRectF(x - bw / 2.0, y - bh / 2.0, bw, bh), 6.0, 6.0)
            p.setPen(QPen(_qc((52, 58, 64), al)))
            p.drawText(QPointF(x - tw / 2.0, y + int(fpx) * 0.36), text)

INT_RE = re.compile(r"[+-]?[0-9]+")

def validate(text):
    s = text.strip()
    if not s:
        return None, "Введите целое число"
    if not INT_RE.fullmatch(s):
        return None, "Допустимы только целые числа, например 42 или -7 (без пробелов, точек и букв)"
    value = int(s)
    if abs(value) > MAX_ABS:
        return None, f"Число слишком большое: допустимо от -{MAX_ABS} до {MAX_ABS}"
    return value, None

STYLE = """
QWidget { font-family: "Segoe UI", "Inter", "Noto Sans", "DejaVu Sans", Arial, sans-serif; font-size: 14px; color: #212529; }
QLineEdit { background: white; border: 2px solid #ced4da; border-radius: 9px; padding: 6px 10px; font-size: 20px; }
QLineEdit:focus { border-color: #4dabf7; }
QLineEdit[bad="true"] { border-color: #fa5252; background: #fff5f5; }
QPushButton { border: none; border-radius: 9px; color: white; font-weight: 600; font-size: 16px; padding: 8px; }
QPushButton:disabled { background: #ced4da; color: #868e96; }
QPushButton#insert { background: #2f9e44; }
QPushButton#insert:hover:enabled { background: #37b24d; }
QPushButton#delete { background: #e03131; }
QPushButton#delete:hover:enabled { background: #f03e3e; }
QPushButton#find { background: #1c7ed6; }
QPushButton#find:hover:enabled { background: #228be6; }
QPushButton#skip { background: #495057; font-size: 13px; padding: 5px 12px; }
QPushButton#skip:hover:enabled { background: #343a40; }
QPushButton#skip:checked { background: #f08c00; }
QPushButton#skip:checked:hover { background: #e67700; }
QPushButton#clear { background: #495057; font-size: 13px; padding: 5px 12px; }
QPushButton#clear:hover { background: #c92a2a; }
QLabel#warn { color: #e03131; font-weight: 600; }
QLabel#status { background: white; border: 1px solid #ced4da; border-radius: 9px; padding: 8px 12px; font-size: 15px; }
QLabel#muted { color: #6c757d; }
"""

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Красно-черное дерево")
        self.resize(1240, 840)
        self.setMinimumSize(900, 620)
        self.setStyleSheet(STYLE)
        self.tree = TracedRedBlackTree()

        root = QVBoxLayout(self)
        root.setContentsMargins(22, 16, 22, 14)
        root.setSpacing(10)

        self.edit = QLineEdit()
        self.edit.setPlaceholderText("Введите целое число")
        self.edit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.edit.setFixedWidth(320)
        self.edit.setMinimumHeight(46)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(self.edit)
        row.addStretch(1)
        root.addLayout(row)

        self.warn = QLabel("")
        self.warn.setObjectName("warn")
        self.warn.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.warn.setFixedHeight(22)
        root.addWidget(self.warn)

        self.btn_insert = QPushButton("Вставить")
        self.btn_delete = QPushButton("Удалить")
        self.btn_find = QPushButton("Найти")
        self.btn_insert.setObjectName("insert")
        self.btn_delete.setObjectName("delete")
        self.btn_find.setObjectName("find")
        buttons = QHBoxLayout()
        buttons.setSpacing(14)
        for b in (self.btn_insert, self.btn_delete, self.btn_find):
            b.setMinimumHeight(46)
            b.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            buttons.addWidget(b, 1)
        root.addLayout(buttons)

        self.canvas = TreeCanvas()
        root.addWidget(self.canvas, 1)

        self.status = QLabel("Введите число и выберите действие")
        self.status.setObjectName("status")
        self.status.setWordWrap(True)
        self.status.setMinimumHeight(56)
        root.addWidget(self.status)

        bottom = QHBoxLayout()
        bottom.setSpacing(10)
        lbl = QLabel("Скорость:")
        lbl.setObjectName("muted")
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setRange(1, 15)
        self.slider.setValue(7)
        self.slider.setFixedWidth(180)
        self.speed_label = QLabel("")
        self.speed_label.setObjectName("muted")
        self.speed_label.setMinimumWidth(42)

        self.btn_skip = QPushButton("Пропустить анимацию")
        self.btn_skip.setObjectName("skip")
        self.btn_skip.setCheckable(True)
        self.btn_skip.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_skip.setToolTip("Включено: все следующие операции выполняются без анимации.\n"
                                 "Нажмите ещё раз, чтобы вернуть анимацию.")
        self.btn_clear = QPushButton("Очистить дерево")
        self.btn_clear.setObjectName("clear")
        self.btn_clear.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_clear.setToolTip("Удалить все элементы из дерева")
        self.step_label = QLabel("")
        self.step_label.setObjectName("muted")
        self.count_label = QLabel("")
        self.count_label.setObjectName("muted")
        bottom.addWidget(lbl)
        bottom.addWidget(self.slider)
        bottom.addWidget(self.speed_label)
        bottom.addSpacing(10)
        bottom.addWidget(self.btn_skip)
        bottom.addWidget(self.btn_clear)
        bottom.addStretch(1)
        bottom.addWidget(self.step_label)
        bottom.addSpacing(14)
        bottom.addWidget(self.count_label)
        root.addLayout(bottom)

        self.edit.textChanged.connect(self._refresh_warning)
        self.edit.returnPressed.connect(lambda *_: self._run("insert"))
        self.btn_insert.clicked.connect(lambda *_: self._run("insert"))
        self.btn_delete.clicked.connect(lambda *_: self._run("delete"))
        self.btn_find.clicked.connect(lambda *_: self._run("find"))
        self.btn_skip.toggled.connect(self._on_skip_toggled)
        self.btn_clear.clicked.connect(lambda *_: self._clear_tree())
        self.slider.valueChanged.connect(self._on_speed)
        self.canvas.message.connect(self.status.setText)
        self.canvas.step.connect(self._on_step)
        self.canvas.finished.connect(self._on_finished)

        self._on_speed(self.slider.value())
        self._update_counter()
        self.canvas.set_frame(self.tree.static_frame())
        self.edit.setFocus()

    def _set_bad(self, bad):
        self.edit.setProperty("bad", bad)
        self.edit.style().unpolish(self.edit)
        self.edit.style().polish(self.edit)

    def _refresh_warning(self, *_):
        text = self.edit.text()
        if not text.strip():
            self.warn.setText("")
            self._set_bad(False)
            return
        _, err = validate(text)
        self.warn.setText("⚠ " + err if err else "")
        self._set_bad(err is not None)

    def _on_speed(self, v):
        factor = 0.25 * 1.3 ** (v - 1)
        self.canvas.speed = factor
        self.speed_label.setText(f"×{factor:.1f}")

    def _on_step(self, i, n):
        self.step_label.setText(f"Шаг {i} из {n}")

    def _update_counter(self):
        self.count_label.setText(f"Элементов: {self.tree.size}")

    def _set_busy(self, busy):
        for w in (self.edit, self.btn_insert, self.btn_delete, self.btn_find):
            w.setEnabled(not busy)

    def _on_skip_toggled(self, checked):
        was_playing = self.canvas.is_playing()
        if checked:
            self.canvas.skip()
            if not was_playing:
                self.status.setText("Анимация отключена: операции выполняются сразу, без пошагового показа.")
        elif not was_playing:
            self.status.setText("Анимация снова включена.")
        if self.edit.isEnabled():
            self.edit.setFocus()

    def _clear_tree(self):
        count = self.tree.size
        self.tree = TracedRedBlackTree()
        self.canvas.set_frame(self.tree.static_frame())
        self._set_busy(False)
        self._update_counter()
        self.step_label.setText("")
        self.status.setText(f"Дерево очищено. Удалено элементов: {count}." if count else "Дерево уже пусто.")
        self.edit.setFocus()

    def _on_finished(self):
        self._set_busy(False)
        self.edit.setFocus()
        self.edit.selectAll()

    def _run(self, op):
        if self.canvas.is_playing():
            return
        value, err = validate(self.edit.text())
        if err:
            self.warn.setText("⚠ " + err)
            self._set_bad(True)
            QMessageBox.warning(self, "Некорректный ввод", err)
            self.edit.setFocus()
            self.edit.selectAll()
            return

        tree = self.tree
        before = tree.size
        skip_anim = self.btn_skip.isChecked()
        fits = (before + 1 <= LIMIT) if op == "insert" else (before <= LIMIT)
        animate = fits and not skip_anim
        tree.frames = []
        tree.recording = animate
        try:
            if op == "insert":
                tree.insert(value)
                ok = True
            elif op == "delete":
                ok = tree.delete(value)
            else:
                ok = tree.find(value)
        finally:
            tree.recording = False
        frames, tree.frames = tree.frames, []
        self._update_counter()

        if animate and frames:
            self.step_label.setText("")
            self._set_busy(True)
            self.canvas.play(frames)
            return

        n = tree.size
        if op == "insert":
            msg = f"Число {value} вставлено."
        elif op == "delete":
            msg = f"Число {value} удалено." if ok else f"Числа {value} в дереве нет."
        else:
            msg = f"Число {value} найдено." if ok else f"Числа {value} в дереве нет."
        if n > LIMIT:
            self.canvas.show_placeholder(n)
            msg += f" В дереве {n} элементов – больше {LIMIT}, поэтому оно не рисуется."
            self.status.setText(msg)
        else:
            if before > LIMIT:
                msg += f" Элементов стало {n} – дерево снова можно показать."
            self.status.setText(msg)
            frame = tree.static_frame(msg)
            if skip_anim:
                self.canvas.set_frame(frame)
            else:
                self.canvas.play([frame], from_empty=True)
        self.step_label.setText("")
        self.edit.setFocus()
        self.edit.selectAll()

def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
