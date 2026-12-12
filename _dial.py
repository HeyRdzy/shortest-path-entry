def run(N, adj, ans, groups, maxw, INF=1 << 62):
    size = 1
    while size <= maxw:
        size <<= 1
    mask = size - 1
    for s, g in groups.items():
        dist = [INF] * N
        state = bytearray(N)
        for t in g:
            state[t] = 1
        rem = len(g)
        dist[s] = 0
        buckets = [[] for _ in range(size)]
        buckets[0].append(s)
        pending = 1
        cur = 0
        while pending and rem:
            b = buckets[cur & mask]
            if not b:
                cur += 1
                continue
            u = b.pop()
            pending -= 1
            st = state[u]
            if st == 2:
                continue
            state[u] = 2
            if st:
                rem -= 1
                if not rem:
                    break
            for e in adj[u]:
                v = e & 32767
                nd = cur + (e >> 15)
                if nd < dist[v]:
                    dist[v] = nd
                    buckets[nd & mask].append(v)
                    pending += 1
        for t, idxs in g.items():
            dt = dist[t]
            a = "-1" if dt >= INF else str(dt)
            for i in idxs:
                ans[i] = a
