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

    def leaves(self):
        return self._leaves(self.root)

    def _leaves(self, node):
        if node is None:
            return 
        self._leaves(node.left)
        if not node.left and not node.right:
            print(node.data)
        self._leaves(node.right)


btree = BinaryTree()

lst = list(map(int, input().split()))
for el in lst:
    if el != 0:
        btree.append(el)

btree.leaves()
