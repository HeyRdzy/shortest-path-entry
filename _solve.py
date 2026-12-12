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


def _stream(path):
    scan = _json.make_scanner(_C())
    adj = None
    ans = None
    groups = {}
    gget = groups.get
    N = M = Q = 0
    maxw = 0
    edges_left = 0
    idx = 0
    carry = b""
    with open(path, "rb") as f:
        while True:
            chunk = f.read(32768)
            if chunk:
                buf = carry + chunk
                cut = buf.rfind(b"\n")
                if cut < 0:
                    if len(buf) > 65536:
                        raise ValueError
                    carry = buf
                    continue
                seg = buf[:cut + 1]
                carry = buf[cut + 1:]
            else:
                seg = carry
                carry = b""
            if seg:
                if ans is None:
                    nl = seg.find(b"\n")
                    hdr = seg[:nl].split() if nl >= 0 else seg.split()
                    if len(hdr) != 3 or b"\t" in seg or b"\r" in seg:
                        raise ValueError
                    N, M, Q = int(hdr[0]), int(hdr[1]), int(hdr[2])
                    seg = seg[nl + 1:] if nl >= 0 else b""
                    edges_left = M
                    adj = [[] for _ in range(N)] if M else []
                    ans = [None] * Q
                while seg:
                    if edges_left == 0:
                        part, seg = seg, b""
                        nlines = 0
                    elif edges_left > len(seg) // 6:
                        part, seg = seg, b""
                        nlines = -1
                    else:
                        lines = seg.count(b"\n")
                        if seg[-1:] != b"\n":
                            lines += 1
                        if edges_left >= lines:
                            part, seg = seg, b""
                            nlines = lines
                        else:
                            p = -1
                            for _ in range(edges_left):
                                p = seg.find(b"\n", p + 1)
                            part, seg = seg[:p + 1], seg[p + 1:]
                            nlines = edges_left
                    s = part.translate(T)
                    if s[-1:] == b",":
                        s = s[:-1]
                    nums = scan("[" + s.decode() + "]", 0)[0]
                    it = iter(nums)
                    if edges_left > 0:
                        if len(nums) % 3:
                            raise ValueError
                        edges_left -= len(nums) // 3 if nlines < 0 else nlines
                        for u, v, w in zip(it, it, it):
                            adj[u].append((w << 15) | v)
                            if w > maxw:
                                maxw = w
                    elif M == 0:
                        if len(nums) % 2:
                            raise ValueError
                        for a, b in zip(it, it):
                            ans[idx] = "0" if a == b else "-1"
                            idx += 1
                    else:
                        if len(nums) % 2:
                            raise ValueError
                        for a, b in zip(it, it):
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
            if not chunk:
                break
    if ans is None or edges_left != 0 or idx != Q:
        raise ValueError
    return N, M, Q, adj, maxw, ans, groups


def _generic(path):
    with open(path, "rb") as f:
        nums = list(map(int, f.read().split()))
    N, M, Q = nums[0], nums[1], nums[2]
    adj = [[] for _ in range(N)]
    maxw = 0
    i = 3
    for _ in range(M):
        u, v, w = nums[i], nums[i + 1], nums[i + 2]
        i += 3
        adj[u].append((w << 15) | v)
        if w > maxw:
            maxw = w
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
            g = groups.get(a)
            if g is None:
                groups[a] = {b: [idx]}
            else:
                lst = g.get(b)
                if lst is None:
                    g[b] = [idx]
                else:
                    lst.append(idx)
    return N, M, Q, adj, maxw, ans, groups


def _gridlike(adj, N):
    # Sampled edge locality: grid-like graphs have |u-v| << N and make
    # bidirectional search explore most of the graph per pair, so a few
    # per-source SSSP runs beat many bidir runs there. Random graphs
    # (the repeated-pairs shape) are not local and keep bidir.
    lim = N >> 3
    tot = 0
    loc = 0
    step = N // 256 or 1
    for u in range(0, N, step):
        for e in adj[u]:
            tot += 1
            if abs(u - (e & 32767)) <= lim:
                loc += 1
            if tot >= 1024:
                return loc * 5 > tot * 3
    return tot > 0 and loc * 5 > tot * 3


def main(name):
    path = "/input/" + name
    try:
        N, M, Q, adj, maxw, ans, groups = _stream(path)
    except (ValueError, IndexError, StopIteration):
        N, M, Q, adj, maxw, ans, groups = _generic(path)
    if groups:
        ngroups = len(groups)
        pairs = 0
        for g in groups.values():
            pairs += len(g)
        if pairs <= 32 and Q >= 1000 and pairs <= 8 * ngroups and not (pairs > 2 * ngroups and _gridlike(adj, N)):
            from _bidir import run
            adj_r = [[] for _ in range(N)]
            for u, lst in enumerate(adj):
                for e in lst:
                    adj_r[e & 32767].append((e & ~32767) | u)
            run(N, adj, adj_r, ans, groups)
        elif maxw >= 10 ** 11 and N >= 15000 and ngroups <= 8:
            from _chain import run
            run(N, adj, ans, groups)
        elif maxw <= 64 and ngroups <= 16 and M >= 2 * N:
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

