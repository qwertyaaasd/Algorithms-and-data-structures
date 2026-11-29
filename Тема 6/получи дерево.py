import sys
sys.setrecursionlimit(10**6)

def dfs(start):
    visited[start] = True
    for v in graph[start]:
        if not visited[v]:
            pairs.append((start, v))
            dfs(v)



n, m = map(int, input().split())

graph = {i + 1: set() for i in range(n)}
for i in range(m):
    u, v = map(int, input().split())
    graph[u].add(v)
    graph[v].add(u)

visited = [False] * (n + 1)
pairs = []
for v in graph:
    if not visited[v]:
        dfs(v)

for u, v in pairs:
    print(u, v)
