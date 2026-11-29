import sys
sys.setrecursionlimit(10000)

def dfs(v, parent, comp):
    global cycle
    color[v] = 'gray'
    comp.append(v)
    for u in graph[v]:
        if u == parent:
            continue
        if color[u] == 'white':
            dfs(u, v, comp)
        if color[u] == 'gray':
            cycle = True
    color[v] = 'black'


n, m = map(int, input().split())

mat = []
graph = {i + 1: set() for i in range(n)}
for i in range(m):
    i, j = map(int, input().split())
    graph[i].add(j)
    graph[j].add(i)

color = ['white'] * (n + 1)
cycle = False
components = []

for v in graph:
    if color[v] == 'white':
        comp = []
        dfs(v, -1, comp)
        components.append(comp)
        if cycle:
            break

if len(components) == 1 and not cycle:
    print('YES')
else:
    print('NO')