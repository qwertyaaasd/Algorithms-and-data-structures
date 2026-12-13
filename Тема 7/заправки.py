import heapq

def dj(graph, s, f):
    dist = {node: float('inf') for node in graph}
    dist[s] = 0

    pq = []
    heapq.heappush(pq, (0, s))
    while pq:
        d, v = heapq.heappop(pq)
        if v == f:
            return dist[v]

        if d > dist[v]:
            continue

        for u, w in graph[v].items():
            new_d = w + d
            if new_d < dist[u]:
                dist[u] = new_d
                heapq.heappush(pq, (new_d, u))

    return dist[f]


n = int(input())
prices = list(map(int, input().split()))
m = int(input())
graph = {i: {} for i in range(1, n + 1)}
for i in range(m):
    v, u = map(int, input().split())
    graph[v][u] = prices[v - 1]
    graph[u][v] = prices[u - 1]

ans = dj(graph, 1, n)
if ans == float('inf'):
    print(-1)
else:
    print(ans)