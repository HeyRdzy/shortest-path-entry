from _heapq import heappush, heappop, heapify


def run(N, adj, ans, groups, push=heappush, pop=heappop, INF=1 << 62):
    for s, g in groups.items():
        dist = [INF] * N
        state = bytearray(N)
        for t in g:
            state[t] = 1
        rem = len(g)
        dist[s] = 0
        heap = [s]
        while heap:
            x = pop(heap)
            u = x & 32767
            d = x >> 15
            st = state[u]
            if st == 2:
                continue
            state[u] = 2
            if st:
                rem -= 1
                if not rem:
                    break
            au = adj[u]
            if len(au) > 512:
                bulk = []
                ba = bulk.append
                for e in au:
                    v = e & 32767
                    nd = d + (e >> 15)
                    if nd < dist[v]:
                        dist[v] = nd
                        ba((nd << 15) | v)
                if bulk:
                    heap += bulk
                    heapify(heap)
                continue
            for e in au:
                v = e & 32767
                nd = d + (e >> 15)
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 15) | v)
        for t, idxs in g.items():
            dt = dist[t]
            a = "-1" if dt >= INF else str(dt)
            for i in idxs:
                ans[i] = a
