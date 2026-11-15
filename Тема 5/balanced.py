class Node:
    def __init__(self, data):
        self.data = data
        self.left = None
        self.right = None
        self.h = 1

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

        for nd in lst[::-1]:
            if nd.left is None:
                nleft = 0
            else:
                nleft = nd.left.h
            if nd.right is None:
                nright = 0
            else:
                nright = nd.right.h
            nd.h = 1 + max(nleft, nright)

        return node

    def balanced(self):
        return self._balanced(self.root)

    def _balanced(self, node):
        if node is None:
            return True

        if node.left is None:
            hleft = 0
        else:
            hleft = node.left.h

        if node.right is None:
            hright = 0
        else:
            hright = node.right.h

        if abs(hright - hleft) > 1:
            return False

        return self._balanced(node.left) and self._balanced(node.right)


btree = BinaryTree()

lst = list(map(int, input().split()))
for el in lst:
    if el != 0:
        btree.append(el)

if btree.balanced():
    print('YES')
else:
    print('NO')