import sys
sys.setrecursionlimit(100000)

def dfs(v):
    global cycle
    color[v] = 'gray'
    for u in graph[v]:
        if color[u] == 'white':
            dfs(u)
        if color[u] == 'gray':
            cycle = True
    color[v] = 'black'


n = int(input())

mat = []
for i in range(n):
    mat.append(input().split())

graph = {i + 1: set() for i in range(n)}
for i in range(n):
    for j in range(n):
        if mat[i][j] == '1':
            graph[i + 1].add(j + 1)

color = ['white'] * (n + 1)
cycle = False
for v in graph:
    if color[v] == 'white':
        dfs(v)
        if cycle:
            print(1)
            break
else:
    print(0)