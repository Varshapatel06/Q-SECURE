"""BB84 with intercept-resend Eve and bit-flip channel noise (NumPy simulation).

For one-qubit BB84 states: same basis -> deterministic bit,
other basis -> fair coin (Born rule, |<+|0>|^2 = 1/2)."""
import hashlib
import numpy as np
from qkd.common import Result, QBER_LIMIT, bits_to_bytes
from qkd.postprocess import cascade, toeplitz_hash, h2

def _measure(bits, prep, meas, rng):
    return np.where(prep == meas, bits, rng.integers(0, 2, len(bits))).astype(np.uint8)

def run_bb84(n=4000, noise=0.0, eve_fraction=0.0, sample_fraction=0.25,
             seed=None, trace_rows=20, postprocess=True) -> Result:
    if n < 1 or not (0 <= noise <= 1 and 0 <= eve_fraction <= 1
                     and 0 < sample_fraction < 1):
        raise ValueError("bad parameters")
    rng = np.random.default_rng(seed)   # reproducible; NOT cryptographic randomness
    rand = lambda: rng.integers(0, 2, n, dtype=np.uint8)
    a_bits, a_bases = rand(), rand()    # basis 0 = '+', 1 = 'x'

    # Eve: measure in random basis, re-send what she saw in that basis
    hit = rng.random(n) < eve_fraction
    e_bases = rand()
    e_bits = _measure(a_bits, a_bases, e_bases, rng)
    ch_bits = np.where(hit, e_bits, a_bits)
    ch_bases = np.where(hit, e_bases, a_bases)

    b_bases = rand()
    b_bits = _measure(ch_bits, ch_bases, b_bases, rng)
    b_bits ^= (rng.random(n) < noise).astype(np.uint8)

    match = a_bases == b_bases
    ka, kb = a_bits[match], b_bits[match]
    res = Result("BB84", n, noise, eve_fraction, seed, sifted_length=int(match.sum()))

    sym = "+x"
    res.trace = [{
        "i": i, "alice_bit": int(a_bits[i]), "alice_basis": sym[a_bases[i]],
        "eve_basis": sym[e_bases[i]] if hit[i] else "-",
        "bob_basis": sym[b_bases[i]], "bob_bit": int(b_bits[i]),
        "kept": bool(match[i])} for i in range(min(n, trace_rows))]

    if len(ka) < 2:
        res.status = "ABORT_NO_KEY"
        return res

    # disclose a random sample, then throw those bits away
    m = max(1, int(len(ka) * sample_fraction))
    idx = rng.permutation(len(ka))
    s, rest = idx[:m], idx[m:]
    res.sample_size = m
    res.qber = float(np.mean(ka[s] != kb[s]))
    res.true_qber = float(np.mean(ka != kb))
    if res.qber > QBER_LIMIT:
        res.status = "ABORT_QBER"
        return res
    if not postprocess:
        res.raw_alice, res.raw_bob = ka[rest].copy(), kb[rest].copy()
        res.status = "SAFE"
        return res

    ka, kb = ka[rest], kb[rest]
    res.raw_alice, res.raw_bob = ka.copy(), kb.copy()   # before error correction (for the "no EC" demo)
    kb, res.leaked_bits = cascade(ka, kb, res.qber, rng)
    # 64-bit confirmation tag (counted as leaked)
    tag = lambda k: hashlib.sha256(np.packbits(k).tobytes()).digest()[:8]
    if tag(ka) != tag(kb):
        res.status = "ABORT_MISMATCH"
        return res

    q_up = min(0.5, res.qber + np.sqrt(res.qber*(1-res.qber)/m))
    length = int(len(ka)*(1 - h2(q_up))) - res.leaked_bits - 64 - 64
    length = max(0, length) // 8 * 8
    if length == 0:
        res.status = "ABORT_NO_KEY"
        return res
    pa_seed = rng.integers(0, 2, len(ka) + length - 1)
    res.final_key = bits_to_bytes(toeplitz_hash(ka, length, pa_seed))
    res.bob_key = bits_to_bytes(toeplitz_hash(kb, length, pa_seed))
    res.final_key_length = length
    res.status = "SAFE"
    return res

def theory_qber(noise, eve):
    """QBER = p + f/4 - p*f/2  (independent noise and intercept-resend)."""
    return noise + eve/4 - noise*eve/2

if __name__ == "__main__":
    for name, kw in [("Ideal", {}), ("Noisy 4%", {"noise": .04}),
                     ("Full Eve", {"eve_fraction": 1.0})]:
        r = run_bb84(seed=1, **kw)
        print(f"{name:9} sifted={r.sifted_length} QBER={r.qber:.2%} "
              f"final_key={r.final_key_length} {r.status}")
