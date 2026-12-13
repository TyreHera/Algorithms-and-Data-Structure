'''Класс узла дерева. Узел содержит данные, ссылки на родителя и своих потомков, а также цвет.
Новый узел всегда создается красным.'''
class Node:
    def __init__(self, data = None):
        self.data = data
        self.parent = None
        self.left = None
        self.right = None
        self.color = "RED"


'''Конструктор класса красно-черного дерева. Создаем вспомогательный фиктивный узел (черный лист) NIL,
на который будут ссылаться другие узлы дерева при отсутствии потомков. Черный цвет узла NIL нужен,
чтобы не возникало ошибок при балансировке дерева.'''
class RedBlackTree:
    def __init__(self):
        self.NIL = Node()
        self.NIL.color = "BLACK"
        self.NIL.left = self.NIL
        self.NIL.right = self.NIL
        self.root = self.NIL


    '''Классический поиск в BST. Начинаем с корня и идем, пока не дошли до черного листа NIL.
    В зависимости от значения в узле либо возвращаем правду, либо переходим к его потомкам.'''
    def find(self, data):
        node = self.root
        while node != self.NIL:
            if node.data == data:
                return True
            elif data < node.data:
                node = node.left
            else:
                node = node.right
        return False


    '''Начало вставки аналогично вставке в BST. Создаем новый красный узел, затем ищем место для вставки
    и вставляем новый узел. Если родитель был красным, то нужно выполнить балансировку после вставки.'''
    def insert(self, data):
        new_node = Node(data)
        new_node.left = self.NIL
        new_node.right = self.NIL
        # Если корень дерева пуст, то делаем новый узел корнем.
        if self.root == self.NIL:
            self.root = new_node
            self.root.color = "BLACK"
            return
        node = self.root
        # Создаем переменную parent, для запоминания родителя.
        parent = None
        while node != self.NIL:
            parent = node
            if data < node.data:
                node = node.left
            else:
                node = node.right
        new_node.parent = parent
        if data < parent.data:
            parent.left = new_node
        else:
            parent.right = new_node

        # Если родитель красный, то делаем балансировку после вставки.
        if parent.color == "RED":
            self.fix_insert(new_node)


    '''Балансировку после вставки выполняем до тех пор, пока цвет отца (родителя) красный,
    либо мы не дошли до корня. Существуют 3 случая, которые нужно по-своему обработать.
    При этом еще нужно учитывать, что отец может быть как левым потомком деда, так и правым потомком.'''
    def fix_insert(self, node):
        while node.parent.color == "RED":
            father = node.parent
            grandpa = father.parent
            # Отец является левым потомком деда.
            if grandpa.left == father:
                uncle = grandpa.right
                # Случай 1. Красный дядя.
                if uncle.color == "RED":
                    grandpa.color = "RED"
                    father.color = "BLACK"
                    uncle.color = "BLACK"
                    node = grandpa
                else:
                    # Случай 3. Дядя черный, а node является левым потомком отца.
                    if father.left == node:
                        self.right_rotate(grandpa)
                        father.color = "BLACK"
                        grandpa.color = "RED"
                    # Случай 2. Дядя черный, а node является правым потомком отца.
                    else:
                        self.left_rotate(father)
                        self.right_rotate(grandpa)
                        node.color = "BLACK"
                        grandpa.color = "RED"
                    break
            # Если отец является правым потомком деда, то ситуация симметричная. Достаточно все слова left заменить на right, а right – на left.'''
            else:
                uncle = grandpa.left
                if uncle.color == "RED":
                    grandpa.color = "RED"
                    father.color = "BLACK"
                    uncle.color = "BLACK"
                    node = grandpa
                else:
                    if father.right == node:
                        self.left_rotate(grandpa)
                        father.color = "BLACK"
                        grandpa.color = "RED"
                    else:
                        self.right_rotate(father)
                        self.left_rotate(grandpa)
                        node.color = "BLACK"
                        grandpa.color = "RED"
                    break
            # Если дошли до корня, то балансировка завершена.
            if node == self.root:
                break
        # Перекраска могла сделать корень красным, поэтому красим корень в черный.
        self.root.color = "BLACK"


    '''При правом повороте, y (левый потомок x) становится на место x,
    x становится правым потомком y, а левым потомком x становится правое поддерево y.'''
    def right_rotate(self, x):
        y = x.left
        x.left = y.right
        # Если у y есть правый потомок, то нужно обновить ссылку на родителя.
        if y.right != self.NIL:
            y.right.parent = x
        y.right = x
        y.parent = x.parent
        # Если x является корнем, то делаем корнем y.
        if x.parent is None:
            self.root = y
        elif x.parent.right == x:
            x.parent.right = y
        else:
            x.parent.left = y
        x.parent = y


    '''При левом повороте, y (правый потомок x) становится на место x,
    x становится левым потомком y, а правым потомком x становится левое поддерево y.'''
    def left_rotate(self, x):
        y = x.right
        x.right = y.left
        # Если у y есть левый потомок, то нужно обновить ссылку на родителя.
        if y.left != self.NIL:
            y.left.parent = x
        y.left = x
        y.parent = x.parent
        # Если x является корнем, то делаем корнем y.
        if x.parent is None:
            self.root = y
        elif x.parent.right == x:
            x.parent.right = y
        else:
            x.parent.left = y
        x.parent = y


    '''Заменяет поддерево с корнем x поддеревом с корнем y.
    Обновляет только ссылку на потомка для родителя x и ссылку на родителя для y.'''
    def transplant(self, x, y):
        # Если x является корнем, то делаем корнем y.
        if x.parent is None:
            self.root = y
        elif x.parent.left == x:
            x.parent.left = y
        else:
            x.parent.right = y
        y.parent = x.parent


    '''Начало удаления аналогично удалению из BST. Единственное отличие в том,
    что мы запоминаем цвет удаляемого узла – если он был черным, то запускаем балансировку после удаления.'''
    def delete(self, data):
        node = self.root
        while node != self.NIL:
            if data == node.data:
                break
            if data < node.data:
                node = node.left
            else:
                node = node.right
        else:
            # Если узла не найдено, то выходим.
            return
        original_color = node.color
        balance = self.NIL
        # Если нет левого потомка, то вместо удаляемого узла ставим правого потомка
        if node.left == self.NIL:
            balance = node.right
            self.transplant(node, node.right)
        # Если нет правого потомка, то вместо удаляемого узла ставим левого потомка
        elif node.right == self.NIL:
            balance = node.left
            self.transplant(node, node.left)
        # Если есть оба потомка, то ищем узел с максимальным значением в левом поддереве и ставим вместо удаляемого узла этот узел с изменением всех ссылок и запоминанием цвета узла с максимальным значением.
        else:
            max_node = node.left
            while max_node.right != self.NIL:
                max_node = max_node.right
            original_color = max_node.color
            balance = max_node.left
            if node.left == max_node:
                balance.parent = max_node
            else:
                self.transplant(max_node, max_node.left)
                max_node.left = node.left
                max_node.left.parent = max_node
            self.transplant(node, max_node)
            max_node.right = node.right
            max_node.right.parent = max_node
            max_node.color = node.color

        # Если цвет удаляемого узла черный, то запускаем балансировку после удаления.
        if original_color == "BLACK":
            self.fix_delete(balance)


    '''Балансировку после удаления выполняем до тех пор, пока цвет узла черный, либо мы не дошли до корня.
    Существуют 4 случая, которые нужно по-своему обработать. При этом еще нужно учитывать,
    что node может быть как левым потомком отца, так и правым потомком.'''
    def fix_delete(self, node):
        while node != self.root and node.color == "BLACK":
            father = node.parent
            # Левым потомком отца является node.
            if father.left == node:
                brother = father.right
                # Случай 1. Цвет брата красный.
                if brother.color == "RED":
                    brother.color = "BLACK"
                    father.color = "RED"
                    self.left_rotate(father)
                    brother = father.right
                # Случай 2. Все потомки брата черные.
                if brother.left.color == "BLACK" and brother.right.color == "BLACK":
                    brother.color = "RED"
                    node = father
                else:
                    # Случай 3. Правый потомок брата черный, а левый красный.
                    if brother.right.color == "BLACK":
                        brother.color = "RED"
                        brother.left.color = "BLACK"
                        self.right_rotate(brother)
                        brother = father.right
                    # Случай 4. Правый потомок брата красный.
                    brother.color = father.color
                    father.color = "BLACK"
                    brother.right.color = "BLACK"
                    self.left_rotate(father)
                    node = self.root
            # Если node является правым потомком отца, то ситуация симметричная.
            else:
                brother = father.left
                if brother.color == "RED":
                    brother.color = "BLACK"
                    father.color = "RED"
                    self.right_rotate(father)
                    brother = father.left
                if brother.left.color == "BLACK" and brother.right.color == "BLACK":
                    brother.color = "RED"
                    node = father
                else:
                    if brother.left.color == "BLACK":
                        brother.right.color = "BLACK"
                        brother.color = "RED"
                        self.left_rotate(brother)
                        brother = father.left
                    brother.color = father.color
                    father.color = "BLACK"
                    brother.left.color = "BLACK"
                    self.right_rotate(father)
                    node = self.root
        # Если node красный, то достаточно покрасить его в черный.
        node.color = "BLACK"


    '''Функция очистки дерева. Удаляет все узлы из дерева.'''
    def clear(self):
        self.root = self.NIL


    '''Функция, возвращающая высоту дерева. Вызывает вспомогательную скрытую функцию,
    которая возращает высоту отдельного поддерева.'''
    def height(self):
        return self._height(self.root)


    '''Вспомогательная рекурсивная функция, которая возвращает высоту поддерева.'''
    def _height(self, node):
        if node == self.NIL:
            return 0
        return 1 + max(self._height(node.left), self._height(node.right))


    '''Вспомогательная рекурсивная функция, для вывода узлов поддерева.
    Инфиксная форма обхода в глубину (LNR).'''
    def inorder(self, node):
        if node == self.NIL:
            return "|"
        if node == self.root:
            return f"{self.inorder(node.left)} Корень:({node.data})[{node.color}] {self.inorder(node.right)}"
        return f"{self.inorder(node.left)} ({node.data})[{node.color}] {self.inorder(node.right)}"


    '''Функция для вывода дерева через print(). Вызывает вспомогательную функцию.'''
    def __str__(self):
        return self.inorder(self.root)
