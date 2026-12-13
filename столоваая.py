import heapq

def dj(graph, s):
    dist = {node: float('inf') for node in graph}
    dist[s] = 0

    pq = []
    heapq.heappush(pq, (0, s))
    while pq:
        d, v = heapq.heappop(pq)
        # if v == end:
        #     return dist[v]

        if d > dist[v]:
            continue

        for u, w in graph[v].items():
            new_d = d + w
            if new_d < dist[u]:
                dist[u] = new_d
                heapq.heappush(pq, (new_d, u))

    return dist


n, m = map(int, input().split())

graph = {i: {} for i in range(1, n + 1)}
for _ in range(m):
    s, e, l = map(int, input().split())
    graph[s][e] = l
    graph[e][s] = l

max_dist = float('inf')
ind = -1
for i in range(1, n + 1):
    dist = max(dj(graph, i).values())
    if dist < max_dist:
        max_dist = dist
        ind = i

if ind == -1:
    print(1)
else:
    print(ind)
