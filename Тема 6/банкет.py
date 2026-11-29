def dfs(start):
    global flag
    if flag:
        return
    for v in graph[start]:
        if color[v] == 0:
            color[v] = n + 1 - color[start]
            dfs(v)
            if flag:
                return
        elif color[v] == color[start]:
            flag = True
            return


n, m = map(int, input().split())

graph = {i + 1: set() for i in range(n)}
for i in range(m):
    u, v = map(int, input().split())
    graph[u].add(v)
    graph[v].add(u)

flag = False
color = [0] * (n + 1)
for v in graph:
    if color[v] == 0:
        color[v] = 1
        dfs(v)

if not flag:
    print('YES')
    for i in range(n + 1):
        if color[i] == 1:
            print(i, end=' ')
else:
    print('NO')