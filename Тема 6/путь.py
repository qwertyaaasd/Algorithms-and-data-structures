from collections import deque

n = int(input())

mat = []
for i in range(n):
    mat.append(input().split())

s, e = map(int, input().split())

graph = {i + 1: set() for i in range(n)}
for i in range(n):
    for j in range(n):
        if mat[i][j] == '1':
            graph[i + 1].add(j + 1)

INF = float('inf')

visited = [False] * (n + 1)
visited[s] = True
dist = [INF] * (n + 1)
dist[s] = 0 
pred = [-1] * (n + 1)
q = deque([s])

while q:
    node = q.popleft()
    for v in graph[node]:
        if not visited[v]:
            q.append(v)
            visited[v] = True
            dist[v] = dist[node] + 1
            pred[v] = node

if dist[e] == INF:
    print(-1)
elif dist[e] == 0:
    print(dist[e])
else:
    print(dist[e])

    path = [e]
    ver = pred[e]
    while ver != -1:
        path.append(ver)
        ver = pred[ver]

    print(* path[::-1])