import heapq

def dj(graph, s):
    dist = {node: 2009000999 for node in graph}
    dist[s] = 0

    pq = []
    heapq.heappush(pq, (0, s))
    while pq:
        d, v = heapq.heappop(pq)

        if d > dist[v]:
            continue

        for n, weight in graph[v].items():
            new_d = d + weight
            if new_d < dist[n]:
                dist[n] = new_d
                heapq.heappush(pq, (new_d, n))

    return dist


num = int(input())
for _ in range(num):
    n, m = map(int, input().split())
    graph = {i: {} for i in range(n)}
    for _ in range(m):
        i, j, w = map(int, input().split())
        graph[i][j] = w
        graph[j][i] = w

    s = int(input())

    for _, d in dj(graph, s).items():
        print(d, end=' ')
    print()