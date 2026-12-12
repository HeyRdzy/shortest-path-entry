from _heapq import heappush, heappop


def run(N, adj, ans, groups, push=heappush, pop=heappop, INF=1 << 62):
    for s, g in groups.items():
        dist = [INF] * N
        mark = bytearray(N)
        for t in g:
            mark[t] = 1
        rem = len(g)
        dist[s] = 0
        heap = []
        d, u = 0, s
        while True:
            if mark[u]:
                mark[u] = 0
                rem -= 1
                if not rem:
                    break
            bd = -1
            bv = -1
            for e in adj[u]:
                v = e & 32767
                nd = d + (e >> 15)
                if nd < dist[v]:
                    dist[v] = nd
                    if bd < 0 or nd < bd:
                        if bv >= 0:
                            push(heap, (bd, bv))
                        bd = nd
                        bv = v
                    else:
                        push(heap, (nd, v))
            if bv >= 0 and (not heap or bd <= heap[0][0]):
                d, u = bd, bv
                continue
            if bv >= 0:
                push(heap, (bd, bv))
            while heap:
                d, u = pop(heap)
                if d == dist[u]:
                    break
            else:
                break
        for t, idxs in g.items():
            dt = dist[t]
            a = "-1" if dt >= INF else str(dt)
            for i in idxs:
                ans[i] = a
