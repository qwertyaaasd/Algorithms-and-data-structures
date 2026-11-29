import sys
sys.setrecursionlimit(200000)

def dfs(v, comp):
    visited[v] = True
    comp.append(v)
    for u in graph[v]:
        if not visited[u]:
            dfs(u, comp)


n, m = map(int, input().split())

mat = []
graph = {i + 1: set() for i in range(n)}
for i in range(m):
    i, j = map(int, input().split())
    graph[i].add(j)
    graph[j].add(i)

visited = [False] * (n + 1)

components = []
for start in graph:
    if not visited[start]:
        comp = []
        dfs(start, comp)
        components.append(comp)

print(len(components))
for comp in components:
    print(len(comp))
    print(* comp)