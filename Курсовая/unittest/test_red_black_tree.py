import math
import random
import sys
import unittest

from RedBlackTree import RedBlackTree

RED, BLACK = "RED", "BLACK"

def check_properties(tree):
    nil = tree.NIL
    assert nil.color == BLACK, "лист NIL должен быть черным"
    assert tree.root.color == BLACK, "корень должен быть черным"
    if tree.root is not nil:
        assert tree.root.parent is None, "у корня не должно быть родителя"

    count = 0

    def walk(node, parent, low, high):
        nonlocal count
        if node is nil:
            return 1
        count += 1
        assert node.color in (RED, BLACK), f"недопустимый цвет у {node.data}"
        assert node.parent is parent, f"неверная ссылка на родителя у {node.data}"
        if low is not None:
            assert node.data >= low, f"нарушен порядок ключей у {node.data}"
        if high is not None:
            assert node.data <= high, f"нарушен порядок ключей у {node.data}"
        if node.color == RED:
            assert node.left.color == BLACK and node.right.color == BLACK, \
                f"красный узел {node.data} имеет красного потомка"
        left_bh = walk(node.left, node, low, node.data)
        right_bh = walk(node.right, node, node.data, high)
        assert left_bh == right_bh, f"разная черная высота у узла {node.data}"
        return left_bh + (1 if node.color == BLACK else 0)

    walk(tree.root, None, None, None)
    return count


def keys_in_order(tree):
    result, stack, node = [], [], tree.root
    while stack or node is not tree.NIL:
        while node is not tree.NIL:
            stack.append(node)
            node = node.left
        node = stack.pop()
        result.append(node.data)
        node = node.right
    return result


def height(tree):
    best, stack = 0, [(tree.root, 1)]
    while stack:
        node, depth = stack.pop()
        if node is tree.NIL:
            continue
        best = max(best, depth)
        stack.append((node.left, depth + 1))
        stack.append((node.right, depth + 1))
    return best


def build(keys):
    tree = RedBlackTree()
    for key in keys:
        tree.insert(key)
    return tree


class TestInsert(unittest.TestCase):

    def test_01_empty_tree(self):
        tree = RedBlackTree()
        self.assertIs(tree.root, tree.NIL)
        self.assertFalse(tree.find(1))
        self.assertEqual(check_properties(tree), 0)

    def test_02_first_node_is_black_root(self):
        tree = build([10])
        self.assertEqual(tree.root.data, 10)
        self.assertEqual(tree.root.color, BLACK)
        self.assertEqual(check_properties(tree), 1)

    def test_03_insert_with_red_uncle_recolors(self):
        tree = build([10, 5, 15])         
        tree.insert(3)                    
        self.assertEqual(tree.root.data, 10)
        self.assertEqual(tree.root.left.color, BLACK)
        self.assertEqual(tree.root.right.color, BLACK)
        self.assertEqual(tree.root.left.left.data, 3)
        self.assertEqual(tree.root.left.left.color, RED)
        check_properties(tree)

    def test_04_insert_straight_line_rotates(self):
        tree = build([1, 2, 3])
        self.assertEqual(tree.root.data, 2)
        self.assertEqual((tree.root.left.data, tree.root.right.data), (1, 3))
        self.assertEqual(tree.root.left.color, RED)
        self.assertEqual(tree.root.right.color, RED)
        check_properties(tree)

    def test_05_insert_zigzag_double_rotation(self):
        tree = build([3, 1, 2])
        self.assertEqual(tree.root.data, 2)
        self.assertEqual((tree.root.left.data, tree.root.right.data), (1, 3))
        check_properties(tree)

    def test_06_ascending_sequence(self):
        n = 1000
        tree = build(range(n))
        self.assertEqual(check_properties(tree), n)
        self.assertEqual(keys_in_order(tree), list(range(n)))

    def test_07_descending_sequence(self):
        n = 1000
        tree = build(range(n, 0, -1))
        self.assertEqual(check_properties(tree), n)
        self.assertEqual(keys_in_order(tree), list(range(1, n + 1)))

    def test_08_height_is_logarithmic(self):
        rnd = random.Random(7)
        for n in (10, 100, 1000, 20000):
            orders = [list(range(n)), list(range(n, 0, -1)),
                      rnd.sample(range(10 * n), n)]
            for keys in orders:
                tree = build(keys)
                self.assertLessEqual(height(tree), 2 * math.log2(n + 1),
                                     f"n={n}")

    def test_09_duplicates_are_stored(self):
        tree = build([5, 5, 5, 3, 3, 8])
        self.assertEqual(check_properties(tree), 6)
        self.assertEqual(keys_in_order(tree), [3, 3, 5, 5, 5, 8])


class TestFind(unittest.TestCase):

    def test_10_find_existing_and_missing(self):
        keys = random.Random(1).sample(range(1000), 200)
        tree = build(keys)
        for key in keys:
            self.assertTrue(tree.find(key))
        missing = [k for k in range(1000) if k not in set(keys)]
        for key in missing[:200]:
            self.assertFalse(tree.find(key))


class TestRotations(unittest.TestCase):

    def test_11_rotations_preserve_order_and_are_inverse(self):
        tree = build([20, 10, 30, 5, 15, 25, 35])
        before = keys_in_order(tree)
        node = tree.root.left                      
        parent, left, right = node.parent, node.left, node.right

        tree.right_rotate(node)
        self.assertEqual(keys_in_order(tree), before)
        self.assertIs(node.parent, left)           
        self.assertIs(left.parent, parent)

        tree.left_rotate(left)                     
        self.assertEqual(keys_in_order(tree), before)
        self.assertIs(node.parent, parent)         
        self.assertIs(node.left, left)
        self.assertIs(node.right, right)


class TestDelete(unittest.TestCase):

    def test_12_delete_leaf_one_child_two_children(self):
        tree = build([50, 30, 70, 20, 40, 60, 80, 10])
        for key in (10, 20, 30):                    
            tree.delete(key)
            self.assertFalse(tree.find(key))
            check_properties(tree)
        self.assertEqual(keys_in_order(tree), [40, 50, 60, 70, 80])

    def test_13_delete_root_and_everything(self):
        keys = list(range(1, 64))
        tree = build(keys)
        tree.delete(tree.root.data)
        check_properties(tree)
        for key in sorted(keys, reverse=True):
            tree.delete(key)
            check_properties(tree)
        self.assertIs(tree.root, tree.NIL)

    def test_14_delete_missing_key_changes_nothing(self):
        tree = RedBlackTree()
        tree.delete(5)
        self.assertIs(tree.root, tree.NIL)
        tree = build([2, 1, 3])
        tree.delete(99)
        self.assertEqual(keys_in_order(tree), [1, 2, 3])
        check_properties(tree)

    def test_15_delete_one_of_duplicates(self):
        tree = build([4, 4, 4, 1, 9])
        tree.delete(4)
        self.assertEqual(keys_in_order(tree), [1, 4, 4, 9])
        check_properties(tree)


class TestRandomized(unittest.TestCase):

    def test_16_random_operations_against_reference_model(self):
        rnd = random.Random(2024)
        for _ in range(60):
            tree, model = RedBlackTree(), []
            for _ in range(rnd.randint(1, 250)):
                key = rnd.randint(0, 80)
                action = rnd.random()
                if action < 0.55:
                    tree.insert(key)
                    model.append(key)
                elif action < 0.85:
                    tree.delete(key)
                    if key in model:
                        model.remove(key)
                else:
                    self.assertEqual(tree.find(key), key in model)
                self.assertEqual(check_properties(tree), len(model))
                self.assertEqual(keys_in_order(tree), sorted(model))

    def test_17_large_build_and_partial_delete(self):
        rnd = random.Random(5)
        keys = rnd.sample(range(10 ** 6), 20000)
        tree = build(keys)
        self.assertEqual(check_properties(tree), 20000)
        rnd.shuffle(keys)
        for key in keys[:15000]:
            tree.delete(key)
        self.assertEqual(check_properties(tree), 5000)
        self.assertEqual(keys_in_order(tree), sorted(keys[15000:]))


class TestOutput(unittest.TestCase):

    def test_18_str_representation(self):
        self.assertEqual(str(RedBlackTree()), "|")
        text = str(build([2, 1, 3]))
        self.assertIn("Корень:(2)[BLACK]", text)
        self.assertIn("(1)[RED]", text)
        self.assertIn("(3)[RED]", text)


class CompactResult(unittest.TextTestResult):
    def getDescription(self, test):
        return test._testMethodName


def ordered_suite():
    def flatten(suite):
        for item in suite:
            if isinstance(item, unittest.TestSuite):
                yield from flatten(item)
            else:
                yield item

    loaded = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    return unittest.TestSuite(sorted(flatten(loaded), key=lambda t: t._testMethodName))


if __name__ == "__main__":
    runner = unittest.TextTestRunner(verbosity=2, descriptions=False, resultclass=CompactResult)
    runner.run(ordered_suite())
