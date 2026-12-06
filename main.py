"""Sudoku solver entry for the make.fun 64-Grid Sudoku Sprint.

Reads the batch from /input/<id>.in (the only file in /input) and writes the
solutions to /output/<id>.out. Falls back to stdin/stdout when /input does
not exist (local testing only; the grader always mounts /input).

Solver: candidate masks + peer-queue naked-single propagation + MRV search.
Pure stdlib, single file.
"""

import os
import sys

FULL = 0x1FF

BIT_TO_DIGIT = [0] * 512
for _d in range(1, 10):
    BIT_TO_DIGIT[1 << (_d - 1)] = _d

PEERS = []
for _i in range(81):
    _r, _c = _i // 9, _i % 9
    _b = (_r // 3) * 3 + _c // 3
    _s = set()
    for _j in range(9):
        _s.add(_r * 9 + _j)
        _s.add(_j * 9 + _c)
        _s.add((_b // 3) * 27 + (_b % 3) * 3 + (_j // 3) * 9 + _j % 3)
    _s.discard(_i)
    PEERS.append(tuple(_s))
PEERS = tuple(PEERS)


def _propagate(cand, g, stack):
    while stack:
        j = stack.pop()
        bj = cand[j]
        for p in PEERS[j]:
            cp = cand[p]
            if cp & bj:
                cp &= ~bj
                if cp == 0:
                    return False
                cand[p] = cp
                if cp & (cp - 1) == 0:
                    g[p] = BIT_TO_DIGIT[cp]
                    stack.append(p)
    return True


def _search(cand, g):
    best = -1
    best_mask = 0
    best_c = 10
    for i in range(81):
        if g[i] == 0:
            c = cand[i].bit_count()
            if c == 0:
                return False
            if c < best_c:
                best_c = c
                best = i
                best_mask = cand[i]
                if c == 2:
                    break
    if best == -1:
        return True
    m = best_mask
    while m:
        b = m & -m
        m ^= b
        c2 = cand[:]
        g2 = g[:]
        c2[best] = b
        g2[best] = BIT_TO_DIGIT[b]
        if _propagate(c2, g2, [best]):
            if _search(c2, g2):
                g[:] = g2
                return True
    return False


def solve_grid(g):
    cand = [FULL] * 81
    stack = []
    for i, v in enumerate(g):
        if v:
            b = 1 << (v - 1)
            if cand[i] & b == 0:
                return False
            cand[i] = b
            stack.append(i)
    if not _propagate(cand, g, stack):
        return False
    return _search(cand, g)


def solve_batch(data):
    lines = data.split(b"\n")
    n = int(lines[0])
    out = []
    for k in range(n):
        tok = lines[1 + k].strip()
        g = [c - 48 for c in tok]
        if len(g) != 81 or not solve_grid(g):
            out.append(b"0" * 81)
        else:
            out.append(bytes([d + 48 for d in g]))
    return b"\n".join(out) + b"\n"


def main():
    in_dir = "/input"
    out_dir = "/output"
    if not os.path.isdir(in_dir):
        in_dir = os.environ.get("INPUT_DIR", "")
        out_dir = os.environ.get("OUTPUT_DIR", "")
    if in_dir and os.path.isdir(in_dir):
        names = sorted(os.listdir(in_dir))
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        result = solve_batch(data)
        base = name[:-3] if name.endswith(".in") else name
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, base + ".out"), "wb") as f:
            f.write(result)
    else:
        sys.stdout.buffer.write(solve_batch(sys.stdin.buffer.read()))
        sys.stdout.buffer.flush()
    os._exit(0)


if __name__ == "__main__":
    main()
