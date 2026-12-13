import heapq

def dj(graph, s, f):
    dist = [float('inf')] * (n + 1)
    dist[s] = 0

    pq = []
    heapq.heappush(pq, (0, s))
    while pq:
        t, v = heapq.heappop(pq)
        if v == f:
            return dist[f]

        if t > dist[v]:
            continue

        for t_start, u, t_end in graph[v]:
            if t_start >= t:
                if t_end < dist[u]:
                    dist[u] = t_end
                    heapq.heappush(pq, (t_end, u))

    return -1


n = int(input())
d, v = map(int, input().split())
r = int(input())

graph = [[] for _ in range(n + 1)]
for _ in range(r):
    i, t_s, u, t_f = map(int, input().split())
    graph[i].append((t_s, u, t_f))

ans = dj(graph, d, v)
if ans == float('inf'):
    print(-1)
else:
    print(ans)