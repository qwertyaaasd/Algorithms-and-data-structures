def floyd(graph):
    dist = [[float('inf')] * n for _ in range(n)]

    for i in range(n):
        for j in range(n):
            if graph[i][j] > 0:
                dist[i][j] = 1

    for k in range(n):
        for i in range(n):
            for j in range(n):
                dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])

    for i in range(n):
        for j in range(n):
            if dist[i][j] == float('inf'):
                dist[i][j] = 0
            else:
                dist[i][j] = 1

    return dist


n = int(input())
graph = []
for _ in range(n):
    graph.append(list(map(int, input().split())))

for row in floyd(graph):
    print(* row)