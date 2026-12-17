import os
import sys

# Futoshiki solver: bitmask domains, queue-driven propagation
# (singleton peer removal + inequality bound pushing through empty
# cells + hidden singles), then MRV branching with inequality
# degree as tie-break. Inequality chains seed each cell's initial
# value range before search starts.

_PEERS = {}
_UNITS = {}


def _tables(n):
    peers = _PEERS.get(n)
    if peers is None:
        peers = []
        for r in range(n):
            for c in range(n):
                ps = [r * n + k for k in range(n) if k != c]
                ps += [k * n + c for k in range(n) if k != r]
                peers.append(ps)
        units = [[r * n + k for k in range(n)] for r in range(n)]
        units += [[k * n + c for k in range(n)] for c in range(n)]
        _PEERS[n] = peers
        _UNITS[n] = units
    return peers, _UNITS[n]


def _solve(n, givens, less, greater):
    """less[i]: cells that must exceed i. greater[i]: cells below i."""
    peers, units = _tables(n)
    full = (1 << n) - 1
    size = n * n

    # Longest inequality chain ending / starting at each cell bounds
    # its value: depth d means value >= d+1, height h means <= n-h.
    depth = [-1] * size
    height = [-1] * size

    def chain(i, adj, memo):
        v = memo[i]
        if v >= 0:
            return v
        memo[i] = 0  # guard; puzzle graph is acyclic
        best = 0
        for j in adj[i]:
            d = chain(j, adj, memo) + 1
            if d > best:
                best = d
        memo[i] = best
        return best

    masks = [full] * size
    for i in range(size):
        if less[i] or greater[i]:
            d = chain(i, greater, depth)
            h = chain(i, less, height)
            masks[i] = (1 << (n - h)) - (1 << d)
    for i, g in enumerate(givens):
        if g:
            masks[i] = 1 << (g - 1)

    def propagate(masks, stack):
        seen = [0] * size
        while True:
            while stack:
                i = stack.pop()
                m = masks[i]
                if m == seen[i]:
                    continue
                seen[i] = m
                if m == 0:
                    return False
                if m & (m - 1) == 0:
                    for p in peers[i]:
                        mp = masks[p]
                        if mp & m:
                            mp &= ~m
                            if mp == 0:
                                return False
                            masks[p] = mp
                            stack.append(p)
                # i < j: j must exceed min(i)
                keep = ~(((m & -m) << 1) - 1)
                for j in less[i]:
                    mj = masks[j]
                    nm = mj & keep
                    if nm != mj:
                        if nm == 0:
                            return False
                        masks[j] = nm
                        stack.append(j)
                # a < i: a must stay below max(i)
                keep = (1 << (m.bit_length() - 1)) - 1
                for a in greater[i]:
                    ma = masks[a]
                    nm = ma & keep
                    if nm != ma:
                        if nm == 0:
                            return False
                        masks[a] = nm
                        stack.append(a)
            # Hidden singles: a value with one home in a row/column.
            found = False
            for unit in units:
                once = 0
                twice = 0
                assigned = 0
                for i in unit:
                    m = masks[i]
                    twice |= once & m
                    once |= m
                    if m & (m - 1) == 0:
                        assigned |= m
                hidden = once & ~twice & ~assigned
                while hidden:
                    bit = hidden & -hidden
                    hidden ^= bit
                    for i in unit:
                        if masks[i] & bit:
                            if masks[i] != bit:
                                masks[i] = bit
                                stack.append(i)
                                found = True
                            break
            if not found:
                return True

    degree = [len(less[i]) + len(greater[i]) for i in range(size)]

    def search(masks):
        # Branch on the open cell with fewest values (MRV); among
        # ties the most inequality-constrained cell prunes hardest
        # (measured on generated minimal-clue 7x7/8x8 slices).
        best = -1
        best_count = n + 1
        best_deg = -1
        for i, m in enumerate(masks):
            c = m.bit_count()
            if 1 < c and (c < best_count
                          or (c == best_count and degree[i] > best_deg)):
                best_count = c
                best_deg = degree[i]
                best = i
        if best < 0:
            return masks
        m = masks[best]
        while m:
            bit = m & -m
            m ^= bit
            trial = masks[:]
            trial[best] = bit
            if propagate(trial, [best]):
                solved = search(trial)
                if solved is not None:
                    return solved
        return None

    stack = [i for i in range(size)
             if masks[i] & (masks[i] - 1) == 0 or less[i] or greater[i]]
    if not propagate(masks, stack):
        return masks
    solved = search(masks)
    return solved if solved is not None else masks


def solve_batch(data):
    nums = list(map(int, data.split()))
    pos = 1
    out = []
    for _ in range(nums[0]):
        n, k = nums[pos], nums[pos + 1]
        pos += 2
        size = n * n
        givens = nums[pos:pos + size]
        pos += size
        less = [[] for _ in range(size)]
        greater = [[] for _ in range(size)]
        for _ in range(k):
            a = nums[pos] * n + nums[pos + 1]
            b = nums[pos + 2] * n + nums[pos + 3]
            pos += 4
            less[a].append(b)
            greater[b].append(a)
        masks = _solve(n, givens, less, greater)
        for r in range(n):
            row = masks[r * n:(r + 1) * n]
            out.append(" ".join(str(m.bit_length()) for m in row))
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    try:
        for entry in os.listdir(in_dir):
            if entry.endswith(".in"):
                name = entry
                break
    except OSError:
        pass
    if name is None:
        sys.stdout.write(solve_batch(sys.stdin.buffer.read()))
        return
    with open(os.path.join(in_dir, name), "rb") as f:
        result = solve_batch(f.read())
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
        f.write(result)


if __name__ == "__main__":
    main()
