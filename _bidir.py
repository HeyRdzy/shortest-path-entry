from _heapq import heappush, heappop


def run(N, adj, adj_r, ans, groups, push=heappush, pop=heappop, INF=1 << 62):
    for s, g in groups.items():
        for t, idxs in g.items():
            dist_f = [INF] * N
            dist_b = [INF] * N
            dist_f[s] = 0
            dist_b[t] = 0
            heap_f = [s]
            heap_b = [t]
            mu = INF
            while heap_f and heap_b:
                if (heap_f[0] >> 15) + (heap_b[0] >> 15) >= mu:
                    break
                if heap_f[0] <= heap_b[0]:
                    x = pop(heap_f)
                    u = x & 32767
                    d = x >> 15
                    if d != dist_f[u]:
                        continue
                    for e in adj[u]:
                        v = e & 32767
                        nd = d + (e >> 15)
                        if nd < dist_f[v]:
                            dist_f[v] = nd
                            push(heap_f, (nd << 15) | v)
                            db = dist_b[v]
                            if db < INF and nd + db < mu:
                                mu = nd + db
                else:
                    x = pop(heap_b)
                    u = x & 32767
                    d = x >> 15
                    if d != dist_b[u]:
                        continue
                    for e in adj_r[u]:
                        v = e & 32767
                        nd = d + (e >> 15)
                        if nd < dist_b[v]:
                            dist_b[v] = nd
                            push(heap_b, (nd << 15) | v)
                            df = dist_f[v]
                            if df < INF and nd + df < mu:
                                mu = nd + df
            a = "-1" if mu >= INF else str(mu)
            for i in idxs:
                ans[i] = a
