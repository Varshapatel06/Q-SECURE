"""Classical post-processing: Cascade error correction, verification,
Toeplitz privacy amplification. Educational, NOT a finite-key security proof."""
import numpy as np

def h2(q: float) -> float:
    return 0.0 if q <= 0 or q >= 1 else float(-q*np.log2(q) - (1-q)*np.log2(1-q))

def cascade(alice, bob, qber, rng, passes=4):
    """Return (corrected Bob key, number of parity bits leaked)."""
    bob = bob.copy()
    n, leak = len(alice), 0
    blocks = []
    k = max(4, int(0.73 / max(qber, 0.01)))

    def odd(b):
        return (alice[b].sum() + bob[b].sum()) % 2 == 1

    def binary_fix(b):
        nonlocal leak
        while len(b) > 1:
            half = b[:len(b)//2]
            leak += 1
            b = half if odd(half) else b[len(b)//2:]
        bob[b[0]] ^= 1

    for p in range(passes):
        order = np.arange(n) if p == 0 else rng.permutation(n)
        new = [order[i:i+k] for i in range(0, n, k)]
        leak += len(new)
        blocks += new
        # a correction can expose errors in earlier blocks: repeat until clean
        while True:
            bad = [b for b in blocks if odd(b)]
            if not bad:
                break
            binary_fix(min(bad, key=len))
        k *= 2
    return bob, leak

def toeplitz_hash(key, out_len, seed_bits):
    """Universal hash over GF(2). seed_bits (public) has len(key)+out_len-1 bits."""
    n = len(key)
    out = np.empty(out_len, dtype=np.uint8)
    rev = key[::-1].astype(np.int64)
    for i in range(out_len):
        out[i] = np.dot(seed_bits[i:i+n], rev) & 1
    return out
