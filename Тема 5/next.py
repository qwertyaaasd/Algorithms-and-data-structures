import sys

sys.setrecursionlimit(10**6)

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
    
    def contains(self, x):
        result = -1
        current = self.root
        while current is not None:
            if current.data >= x:
                result = current.data
                current = current.left
            else:
                current = current.right

        return result


btree = BinaryTree()

commands = sys.stdin.readlines()
n = int(commands[0])
commands = commands[1::]

prev = 0
for command in commands:
    command = command.split()
    if command[0] == '+':
        btree.append((int(command[1]) + prev) % 10 ** 9)
        prev = 0
    else:
        prev = btree.contains(int(command[1]))
        print(prev)