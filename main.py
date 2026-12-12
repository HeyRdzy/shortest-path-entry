import os
import _json

T = bytes.maketrans(b" \n", b",,")


class _C:
    object_hook = None
    parse_int = int
    parse_float = float
    parse_constant = float
    strict = True
    object_pairs_hook = None
    memo = {}


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    s = data.translate(T)
    if s[-1:] == b",":
        s = s[:-1]
    nums = _json.make_scanner(_C())("[" + s.decode() + "]", 0)[0]
    N, M, Q = nums[0], nums[1], nums[2]
    e3 = 3 + 3 * M
    qs = nums[e3::2]
    qt = nums[e3 + 1::2]
    if M == 0:
        ans = ["0" if a == b else "-1" for a, b in zip(qs, qt)]
    else:
        ans = [None] * Q
        groups = {}
        gget = groups.get
        idx = 0
        for a, b in zip(qs, qt):
            if a == b:
                ans[idx] = "0"
            else:
                g = gget(a)
                if g is None:
                    groups[a] = {b: [idx]}
                else:
                    lst = g.get(b)
                    if lst is None:
                        g[b] = [idx]
                    else:
                        lst.append(idx)
            idx += 1
        if groups:
            us = nums[3:e3:3]
            vs = nums[4:e3:3]
            ws = nums[5:e3:3]
            maxw = max(ws)
            ngroups = len(groups)
            pairs = 0
            for g in groups.values():
                pairs += len(g)
            adj = [[] for _ in range(N)]
            if pairs <= 32 and Q >= 1000 and pairs <= 8 * ngroups:
                from _bidir import run
                adj_r = [[] for _ in range(N)]
                for u, v, w in zip(us, vs, ws):
                    adj[u].append((w << 15) | v)
                    adj_r[v].append((w << 15) | u)
                run(N, adj, adj_r, ans, groups)
            elif maxw >= 10 ** 11 and N >= 15000 and ngroups <= 8:
                from _chain import run
                for u, v, w in zip(us, vs, ws):
                    adj[u].append((w, v))
                run(N, adj, ans, groups)
            else:
                for u, v, w in zip(us, vs, ws):
                    adj[u].append((w << 15) | v)
                if maxw <= 64 and ngroups <= 16 and M >= 2 * N:
                    from _dial import run
                    run(N, adj, ans, groups, maxw)
                elif ngroups > 16:
                    from _touched import run
                    run(N, adj, ans, groups)
                elif any(len(adj[a]) > 512 for a in groups):
                    from _hub import run
                    run(N, adj, ans, groups)
                else:
                    from _enc import run
                    run(N, adj, ans, groups)
    with open("/output/" + name[:-2] + "out", "wb") as f:
        f.write(("\n".join(ans) + "\n").encode())
    os._exit(0)


main()
