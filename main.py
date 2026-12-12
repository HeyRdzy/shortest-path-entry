import os


def _small(path):
    # Inline solver for small inputs: avoids compiling/importing the full
    # streamed parser when the whole case is at most one chunk.
    from _heapq import heappush, heappop
    with open(path, "rb") as f:
        nums = list(map(int, f.read().split()))
    N, M, Q = nums[0], nums[1], nums[2]
    adj = [[] for _ in range(N)]
    i = 3
    for _ in range(M):
        u, v, w = nums[i], nums[i + 1], nums[i + 2]
        i += 3
        adj[u].append((w << 15) | v)
    ans = [None] * Q
    groups = {}
    for idx in range(Q):
        a, b = nums[i], nums[i + 1]
        i += 2
        if M == 0:
            ans[idx] = "0" if a == b else "-1"
        elif a == b:
            ans[idx] = "0"
        else:
            groups.setdefault(a, {}).setdefault(b, []).append(idx)
    INF = 1 << 62
    for s, g in groups.items():
        dist = [INF] * N
        state = bytearray(N)
        for t in g:
            state[t] = 1
        rem = len(g)
        dist[s] = 0
        heap = [s]
        while heap:
            x = heappop(heap)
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
            for e in adj[u]:
                v = e & 32767
                nd = d + (e >> 15)
                if nd < dist[v]:
                    dist[v] = nd
                    heappush(heap, (nd << 15) | v)
        for t, idxs in g.items():
            a = "-1" if dist[t] >= INF else str(dist[t])
            for j in idxs:
                ans[j] = a
    return ans


name = os.listdir("/input")[0]
path = "/input/" + name
if os.stat(path).st_size > 32768:
    from _solve import main
    main(name)
else:
    ans = _small(path)
    with open("/output/" + name[:-2] + "out", "wb") as f:
        f.write(("\n".join(ans) + "\n").encode())
    os._exit(0)
