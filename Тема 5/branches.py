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
        while True:
            if x < current.data:
                if current.left is None:
                    current.left = Node(x)
                    break 
                current = current.left
            elif x > current.data:
                if current.right is None:
                    current.right = Node(x)
                    break 
                current = current.right
            else:
                return node

        return node

    def branches(self):
        return self._branches(self.root)

    def _branches(self, node):
        if node is None:
            return 
        self._branches(node.left)
        if (not node.left and node.right) or (node.left and not node.right):
            print(node.data)
        self._branches(node.right)


btree = BinaryTree()

lst = list(map(int, input().split()))
for el in lst:
    if el != 0:
        btree.append(el)

btree.branches()