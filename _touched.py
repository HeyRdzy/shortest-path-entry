from _heapq import heappush, heappop


def run(N, adj, ans, groups, push=heappush, pop=heappop, INF=1 << 62):
    dist = [INF] * N
    mark = bytearray(N)
    for s, g in groups.items():
        for t in g:
            mark[t] = 1
        rem = len(g)
        touched = [s]
        dist[s] = 0
        heap = [s]
        while heap:
            x = pop(heap)
            u = x & 32767
            d = x >> 15
            if d != dist[u]:
                continue
            if mark[u]:
                mark[u] = 0
                rem -= 1
                if not rem:
                    break
            for e in adj[u]:
                v = e & 32767
                nd = d + (e >> 15)
                dv = dist[v]
                if nd < dv:
                    if dv is INF:
                        touched.append(v)
                    dist[v] = nd
                    push(heap, (nd << 15) | v)
        for t, idxs in g.items():
            dt = dist[t]
            a = "-1" if dt >= INF else str(dt)
            for i in idxs:
                ans[i] = a
            mark[t] = 0
        for v in touched:
            dist[v] = INF
