# Futoshiki Blitz: bitmask backtracking with MRV + inequality bounds.
# Reads /input/<id>.in -> /output/<id>.out, or stdin -> stdout.
# Candidate masks are pruned by row/col usage and inequality chains.
import os
import sys
sys.setrecursionlimit(10000)


def solve_puzzle(n, grid, cons):
    cells = n * n
    less = [[] for _ in range(cells)]    # less[i]: cells that must be > i
    greater = [[] for _ in range(cells)]  # greater[i]: cells that must be < i
    for r1, c1, r2, c2 in cons:
        a, b = r1 * n + c1, r2 * n + c2
        less[a].append(b)
        greater[b].append(a)
    # Static bounds from longest inequality chains: lo[i] <= val <= hi[i].
    lo = [1] * cells
    hi = [n] * cells
    for _ in range(cells):
        changed = False
        for i in range(cells):
            for j in less[i]:
                if lo[j] < lo[i] + 1:
                    lo[j] = lo[i] + 1
                    changed = True
                if hi[i] > hi[j] - 1:
                    hi[i] = hi[j] - 1
                    changed = True
        if not changed:
            break
    bound_mask = [0] * cells
    for i in range(cells):
        m = 0
        for v in range(lo[i], hi[i] + 1):
            m |= 1 << v
        bound_mask[i] = m
    row_mask = [0] * n
    col_mask = [0] * n
    empties = []
    for i, v in enumerate(grid):
        if v:
            row_mask[i // n] |= 1 << v
            col_mask[i % n] |= 1 << v
        else:
            empties.append(i)
    full = (1 << (n + 1)) - 2  # bits 1..n

    def candidates(i):
        m = full & ~row_mask[i // n] & ~col_mask[i % n] & bound_mask[i]
        for j in greater[i]:  # grid[j] < val
            gj = grid[j]
            if gj:
                m &= ~((1 << (gj + 1)) - 1)
        for j in less[i]:  # val < grid[j]
            gj = grid[j]
            if gj:
                m &= (1 << gj) - 1
        return m

    def search(k):
        if k == len(empties):
            return True
        # MRV: pick the remaining empty cell with fewest candidates.
        best, best_m, best_cnt = -1, 0, 99
        for t in range(k, len(empties)):
            i = empties[t]
            m = candidates(i)
            cnt = bin(m).count('1')
            if cnt == 0:
                return False
            if cnt < best_cnt:
                best, best_m, best_cnt = t, m, cnt
                if cnt == 1:
                    break
        empties[k], empties[best] = empties[best], empties[k]
        i = empties[k]
        r, c = i // n, i % n
        m = best_m
        while m:
            bit = m & -m
            m ^= bit
            v = bit.bit_length() - 1
            grid[i] = v
            row_mask[r] |= bit
            col_mask[c] |= bit
            if search(k + 1):
                return True
            row_mask[r] &= ~bit
            col_mask[c] &= ~bit
            grid[i] = 0
        empties[k], empties[best] = empties[best], empties[k]
        return False

    search(0)
    return grid


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ''
    t, p = nums[0], 1
    out = []
    for _ in range(t):
        n, k = nums[p], nums[p + 1]
        p += 2
        grid = nums[p:p + n * n]
        p += n * n
        cons = []
        for _ in range(k):
            cons.append(tuple(nums[p:p + 4]))
            p += 4
        g = solve_puzzle(n, grid, cons)
        for r in range(n):
            out.append(' '.join(map(str, g[r * n:(r + 1) * n])))
    return '\n'.join(out) + '\n'


def main():
    if os.path.isdir('/input'):
        os.makedirs('/output', exist_ok=True)
        for f in os.listdir('/input'):
            if f.endswith('.in'):
                with open('/input/' + f) as fh:
                    res = solve(fh.read())
                with open('/output/' + f[:-3] + '.out', 'w') as fh:
                    fh.write(res)
    else:
        sys.stdout.write(solve(sys.stdin.read()))


if __name__ == '__main__':
    main()
