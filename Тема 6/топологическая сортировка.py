def dfs(start):
    global flag
    visited[start] = True
    for v in graph[start]:
        if pos[start] >= pos[v]:
            flag = False
            return 

        if not visited[v]:
            dfs(v)
            if not flag:
                return 


n, m = map(int, input().split())

graph = {i + 1: set() for i in range(n)}
for i in range(m):
    u, v = map(int, input().split())

    graph[u].add(v)

lst = list(map(int, input().split()))
pos = [0] * (n + 1)
for i in range(n):
    pos[lst[i]] = i + 1

visited = [False] * (n + 1)
flag = True
for v in graph:
    if not visited[v] and flag:
        dfs(v)

if flag:
    print('YES')
else:
    print('NO')