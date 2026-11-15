class Node:
    def __init__(self, data):
        self.data = data
        self.left = None
        self.right = None

class BinaryTree:
    def __init__(self):
        self.root = None

    def append(self, key):
        self.root = self._append(self.root, key)

    def _append(self, node, x):
            if node is None:
                return Node(x)
            current = node
            lst = []
            while True:
                if x < current.data:
                    lst.append(current)
                    if current.left is None:
                        current.left = Node(x)
                        break 
                    current = current.left
                elif x > current.data:
                    lst.append(current)
                    if current.right is None:
                        current.right = Node(x)
                        break 
                    current = current.right
                else:
                    return node
    
            return node

    def find_max(self):
        if self.root is None:
            return str(None)
        return self._find_max(self.root).data

    def _find_max(self, node):
        current = node
        while current.right is not None:
            current = current.right
        return current

    def second_max(self):
        if self.root is None:
            return None

        current = self.root
        parent = 0

        while current.right is not None:
            parent = current
            current = current.right

        if current.left is not None:
            return self._find_max(current.left)

        return parent


btree = BinaryTree()

lst = list(map(int, input().split()))
for el in lst:
    if el != 0:
        btree.append(el)

print(btree.second_max().data)