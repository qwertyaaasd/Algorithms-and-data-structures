import sys

class Node:
    def __init__(self, data):
        self.data = data
        self.left = None
        self.right = None

class BinaryTree:
    def __init__(self):
        self.root = None

    def contains(self, key):
        return self._contains(self.root, key)

    def _contains(self, node, x):
        if node is None:
            return False
        if node.data == x:
            return True
        if x < node.data:
            return self._contains(node.left, x)
        return self._contains(node.right, x)

    def append(self, key):
        self.root = self._append(self.root, key)

    def _append(self, node, x):
        if node is None:
            return Node(x)
        if x < node.data:
            node.left = self._append(node.left, x)
        if x > node.data:
            node.right = self._append(node.right, x)
        return node

    def find_min(self):
        if self.root is None:
            return str(None)
        return self._find_min(self.root).data

    def _find_min(self, node):
        current = node
        while current.left is not None:
            current = current.left
        return current

    def find_max(self):
        if self.root is None:
            return str(None)
        return self._find_max(self.root).data

    def _find_max(self, node):
        current = node
        while current.right is not None:
            current = current.right
        return current

    def delete(self, key):
        self.root = self._delete(self.root, key)

    def _delete(self, node, x):
        if node is None:
            return node
        if x < node.data:
            node.left = self._delete(node.left, x)
        elif x > node.data:
            node.right = self._delete(node.right, x)
        else:
            if node.left is None:
                return node.right
            elif node.right is None:
                return node.left
            node.data = self._find_max(node.left).data
            node.left = self._delete(node.left, node.data)
        return node
                

    def print_tree(self):
        return self._print_tree(self.root)

    def _print_tree(self, node, lvl=0):
        if node is None:
            return node

        self._print_tree(node.left, lvl+1)

        print('.' * lvl + str(node.data))

        self._print_tree(node.right, lvl+1)


btree = BinaryTree()

commands = sys.stdin.readlines()
for command in commands:
    command = command.split()
    if command[0] == 'ADD':
        if btree.contains(int(command[1])):
            print('ALREADY')
        else:
            btree.append(int(command[1]))
            print('DONE')

    if command[0] == 'SEARCH':
        if btree.contains(int(command[1])):
            print('YES')
        else:
            print('NO')
    
    if command[0] == 'DELETE':
        if btree.contains(int(command[1])):
            btree.delete(int(command[1]))
            print('DONE')
        else:
            print('CANNOT')

    if command[0] == 'PRINTTREE':
        btree.print_tree()