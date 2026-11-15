class Node:
    def __init__(self, data):
        self.data = data
        self.left = None
        self.right = None

class BinaryTree:
    def __init__(self):
        self.root = None
        self.size = 1

    def append(self, key):
        self.root = self._append(self.root, key)

    def _append(self, node, x):
        if node is None:
            return Node(x)
        
        current = node
        while True:
            if x < current.data:
                if current.left is None:
                    current.left = Node(x)
                    self.size += 1
                    break 
                current = current.left
            elif x > current.data:
                if current.right is None:
                    current.right = Node(x)
                    self.size += 1
                    break 
                current = current.right
            else:
                return node

        return node

    def find_min(self):
        if self.root is None:
            return str(None)
        return self._find_min(self.root)

    def _find_min(self, node):
        current = node
        while current.left is not None:
            current = current.left
        return current

    def find_max(self):
        if self.root is None:
            return str(None)
        return self._find_max(self.root)

    def _find_max(self, node):
        current = node
        while current.right is not None:
            current = current.right
        return current
    

btree = BinaryTree()

lst = list(map(int, input().split()))
for el in lst:
    if el != 0:
        btree.append(el)

print(btree.size)