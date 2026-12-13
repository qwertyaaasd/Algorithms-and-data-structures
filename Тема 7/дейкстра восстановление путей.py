n, s, f = map(int, input().split())
s -= 1
f -= 1


visited = [False] * n
dist = [float('inf')] * n
dist[s] = 0

graph = []
for _ in range(n):
    graph.append(list(map(int, input().split())))

pred = [-1] * n
for i in range(n):
    min_dist = float('inf')
    min_ind = -1
    for i in range(n):
        if not visited[i] and dist[i] < min_dist:
            min_dist = dist[i]
            min_ind = i

    if min_ind == -1:
        break

    visited[min_ind] = True
    for i in range(n):
        if graph[min_ind][i] >= 0:
            new_dist = dist[min_ind] + graph[min_ind][i]
            if new_dist < dist[i]:
                dist[i] = new_dist
                pred[i] = min_ind

if dist[f] == float('inf'):
    print(-1)
else:
    curr = f
    ans = [curr + 1]
    while pred[curr] != -1:
        curr = pred[curr]
        ans.append(curr + 1)
    print(* ans[::-1])