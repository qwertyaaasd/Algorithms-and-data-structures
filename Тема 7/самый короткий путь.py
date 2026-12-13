def floyd(graph):
    dist = [[float('inf')] * n for _ in range(n)]

    for i in range(n):
        for j in range(n):
            dist[i][j] = graph[i][j]

    for k in range(n):
        for i in range(n):
            for j in range(n):
                if dist[i][k] != float('inf') and dist[k][j] != float('inf'):
                    dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])

    for i in range(n):
        if dist[i][i] < 0:
            return -1
        
    min_dist = float('inf')
    for i in range(n):
        for j in range(n):
            if dist[i][j] < min_dist and i != j:
                min_dist = dist[i][j]

    return min_dist


n = int(input())
graph = []
for _ in range(n):
    graph.append(list(map(int, input().split())))

dist = floyd(graph)
if dist == float('inf'):
    print(-1)
else:
    print(dist)