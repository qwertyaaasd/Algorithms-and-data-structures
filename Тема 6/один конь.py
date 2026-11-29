from collections import deque

n = int(input())
x1, y1 = map(int, input().split())
x2, y2 = map(int, input().split())

moves = [(2, 1), (1, 2), (-1, 2), (-2, 1), 
         (-2, -1), (-1, -2), (1, -2), (2, -1)]

graph = {(i + 1, j + 1): [] for i in range(n) for j in range(n)}
for i in range(n):
    for j in range(n):
        for move in moves:
            if 1 <= (i + 1) + move[0] <= n and 1 <= (j + 1) + move[1] <= n:
                graph[(i + 1, j + 1)].append((i + 1 + move[0], j + 1 + move[1]))

visited = [[False] * (n + 1) for _ in range(n + 1)]
visited[x1][y1] = True
pred = {(x1, y1): None}

q = deque([(x1, y1)])

while q:
    x, y = q.popleft()
    if x == x2 and y == y2:
        break
    for nx, ny in graph[(x, y)]:
        if not visited[nx][ny]:
            q.append((nx, ny))
            visited[nx][ny] = True
            pred[(nx, ny)] = (x, y)

path = []
curr = (x2, y2)
while curr is not None:
    path.append(curr)
    curr = pred[curr]

print(len(path) - 1)
for x, y in path[::-1]:
    print(x, y)