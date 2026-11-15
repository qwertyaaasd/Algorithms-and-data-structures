class Node:
    def __init__(self, data):
        self.data = data
        self.left = None
        self.right = None
        self.freq = 1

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
                current.freq += 1
                return node

        return node

    def increse(self):
        if self.root is None:
            return str(None)
        return self._increase(self.root)

    def _increase(self, node):
        if node is None:
            return
        self._increase(node.left)
        print(node.data, node.freq)
        self._increase(node.right)


btree = BinaryTree()

lst = list(map(int, input().split()))
for el in lst:
    if el != 0:
        btree.append(el)

btree.increse()