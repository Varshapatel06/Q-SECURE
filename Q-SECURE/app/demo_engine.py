"""Demo engine: a small, REAL numpy simulation of every protocol.

Purpose: lets Member 4 build and test the whole website before Members 1-3 push
their code. adapters.py swaps these functions for the real qkd.* ones
automatically once they exist. Same inputs, same output keys (see docs/INTERFACE.md).
Simulation only - not real quantum hardware.
"""
import hashlib
import math
import numpy as np
from scipy.stats import chi2

QBER_THRESHOLD = 0.11


def _rng(seed):
    return np.random.default_rng(seed)


# ---------------------------------------------------------------- BB84
def run_bb84(n_bits=500, noise=0.0, eve_prob=0.0, seed=None, sample_frac=0.2):
    r = _rng(seed)
    a_bits = r.integers(0, 2, n_bits)
    a_bases = r.integers(0, 2, n_bits)          # 0 = + (Z), 1 = x (X)
    eve_on = r.random(n_bits) < eve_prob
    e_bases = r.integers(0, 2, n_bits)
    # Eve measures in her basis; wrong basis -> random result. She resends it.
    e_bits = np.where(e_bases == a_bases, a_bits, r.integers(0, 2, n_bits))
    sent_bits = np.where(eve_on, e_bits, a_bits)
    sent_bases = np.where(eve_on, e_bases, a_bases)
    b_bases = r.integers(0, 2, n_bits)
    b_bits = np.where(b_bases == sent_bases, sent_bits, r.integers(0, 2, n_bits))
    flips = r.random(n_bits) < noise
    b_bits = np.where(flips, 1 - b_bits, b_bits)

    keep = a_bases == b_bases
    sa, sb = a_bits[keep], b_bits[keep]
    n_sift = int(keep.sum())
    k = max(1, int(round(sample_frac * n_sift))) if n_sift else 0
    idx = r.permutation(n_sift)
    samp, rest = idx[:k], idx[k:]
    errors = int((sa[samp] != sb[samp]).sum()) if k else 0
    qber = errors / k if k else 0.0
    return dict(
        protocol="BB84", n_bits=n_bits, noise=noise, eve_prob=eve_prob,
        alice_bits=a_bits, alice_bases=a_bases, eve_active=eve_on,
        bob_bases=b_bases, bob_bits=b_bits, match=keep,
        sifted_length=n_sift, sample_size=k, errors=errors, qber=qber,
        total_errors=int((sa != sb).sum()),
        key_alice=sa[rest], key_bob=sb[rest], key_length=int(len(rest)),
        secure=bool(qber <= QBER_THRESHOLD),
    )


def qber_sweep(kind="noise", values=None, n_bits=1000, repeats=30, noise=0.0, eve_prob=0.0, seed=0):
    """QBER vs noise (kind='noise') or vs Eve fraction (kind='eve'), `repeats` runs per point."""
    values = np.linspace(0, 0.3 if kind == "noise" else 1.0, 11) if values is None else values
    rows = []
    for i, v in enumerate(values):
        for rep in range(repeats):
            kw = dict(noise=v, eve_prob=eve_prob) if kind == "noise" else dict(noise=noise, eve_prob=v)
            res = run_bb84(n_bits, seed=seed + i * 1000 + rep, **kw)
            rows.append(dict(setting=float(v), run=rep, qber=res["qber"], sifted=res["sifted_length"]))
    return rows


# ---------------------------------------------------------------- B92
_S = {"0": np.array([1, 0], complex), "1": np.array([0, 1], complex),
      "+": np.array([1, 1], complex) / math.sqrt(2), "-": np.array([1, -1], complex) / math.sqrt(2)}
_BASIS = {0: ("0", "1"), 1: ("+", "-")}


def _measure(state, basis, r):
    s0, s1 = _BASIS[basis]
    p0 = abs(np.vdot(_S[s0], state)) ** 2
    out = 0 if r.random() < p0 else 1
    return out, _S[(s0, s1)[out]]


def run_b92(n_bits=500, noise=0.0, eve_prob=0.0, seed=None, sample_frac=0.2):
    r = _rng(seed)
    key_a, key_b = [], []
    for _ in range(n_bits):
        bit = int(r.integers(0, 2))
        state = _S["0"] if bit == 0 else _S["+"]
        if r.random() < eve_prob:
            _, state = _measure(state, int(r.integers(0, 2)), r)
        bb = int(r.integers(0, 2))                 # Bob's basis: Z or X
        out, _ = _measure(state, bb, r)
        if r.random() < noise:
            out = 1 - out
        # conclusive: Z gives 1 -> Alice sent |+> (bit 1); X gives '-' -> Alice sent |0> (bit 0)
        if out == 1:
            key_a.append(bit)
            key_b.append(1 if bb == 0 else 0)
    ka, kb = np.array(key_a, int), np.array(key_b, int)
    n = len(ka)
    k = max(1, int(round(sample_frac * n))) if n else 0
    errors = int((ka[:k] != kb[:k]).sum()) if k else 0
    qber = errors / k if k else 0.0
    return dict(protocol="B92", n_bits=n_bits, noise=noise, eve_prob=eve_prob,
                sifted_length=n, kept_fraction=n / n_bits if n_bits else 0.0,
                sample_size=k, errors=errors, qber=qber, key_alice=ka[k:], key_bob=kb[k:],
                key_length=max(0, n - k), secure=bool(qber <= QBER_THRESHOLD))


# ---------------------------------------------------------------- E91
_A = [0, math.pi / 4, math.pi / 2]
_B = [math.pi / 4, math.pi / 2, 3 * math.pi / 4]


def run_e91(n_pairs=3000, noise=0.0, eve_prob=0.0, seed=None):
    r = _rng(seed)
    ia, ib = r.integers(0, 3, n_pairs), r.integers(0, 3, n_pairs)
    sums, cnts = np.zeros((3, 3)), np.zeros((3, 3))
    ka, kb = [], []
    for t in range(n_pairs):
        a, b = _A[ia[t]], _B[ib[t]]
        # singlet correlation; if Eve intercepts, pair becomes a product state -> E = -cos a cos b
        E = -math.cos(a) * math.cos(b) if r.random() < eve_prob else -math.cos(a - b)
        x = 1 if r.random() < 0.5 else -1
        y = x if r.random() < (1 + E) / 2 else -x   # P(y == x) = (1+E)/2
        if r.random() < noise:
            y = -y
        sums[ia[t], ib[t]] += x * y
        cnts[ia[t], ib[t]] += 1
        if (ia[t], ib[t]) in [(1, 0), (2, 1)]:      # matching angles pi/4 and pi/2 -> key
            ka.append(0 if x == 1 else 1)
            kb.append(1 if y == 1 else 0)           # Bob flips (singlet anti-correlation)
    Em = sums / np.maximum(cnts, 1)
    S = Em[0, 0] - Em[0, 2] + Em[2, 0] + Em[2, 2]   # a=0,pi/2 ; b=pi/4,3pi/4
    S = abs(S)
    ka, kb = np.array(ka, int), np.array(kb, int)
    qber = float((ka != kb).mean()) if len(ka) else 0.0
    return dict(protocol="E91", n_pairs=n_pairs, noise=noise, eve_prob=eve_prob,
                chsh_S=float(S), correlations=Em, sifted_length=len(ka), qber=qber,
                key_alice=ka, key_bob=kb, key_length=len(ka),
                entangled=bool(S > 2), secure=bool(S > 2 and qber <= QBER_THRESHOLD))


# ---------------------------------------------------------------- QRNG
def qrng_tests(bits):
    bits = np.asarray(bits, int)
    n = len(bits)
    res = {}
    s = abs(2 * bits.sum() - n) / math.sqrt(n)                       # monobit
    p = math.erfc(s / math.sqrt(2))
    res["Frequency (0/1 balance)"] = (p, p >= 0.01)
    pi = bits.mean()
    runs = 1 + int((bits[1:] != bits[:-1]).sum())                    # runs test
    if abs(pi - 0.5) >= 2 / math.sqrt(n):
        p = 0.0
    else:
        p = math.erfc(abs(runs - 2 * n * pi * (1 - pi)) / (2 * math.sqrt(2 * n) * pi * (1 - pi)))
    res["Runs test"] = (p, p >= 0.01)
    M = 128                                                          # block frequency
    nb = n // M
    if nb >= 1:
        pis = bits[:nb * M].reshape(nb, M).mean(axis=1)
        p = float(chi2.sf(4 * M * ((pis - 0.5) ** 2).sum(), nb))
    else:
        p = float("nan")
    res["Block frequency"] = (p, bool(p >= 0.01))
    nib = bits[:n // 4 * 4].reshape(-1, 4) @ np.array([8, 4, 2, 1])  # entropy of 4-bit words
    pr = np.bincount(nib, minlength=16) / len(nib)
    H = float(-(pr[pr > 0] * np.log2(pr[pr > 0])).sum())
    res["Entropy (bits per 4-bit word)"] = (H, H >= 0.98 * 4)
    return res


def run_qrng(n_bits=10000, bias=0.5, seed=None):
    r = _rng(seed)
    # bias = probability of a 1 (0.5 = fair)
    bits = (r.random(n_bits) < bias).astype(int)
    tests = qrng_tests(bits)
    return dict(bits=bits, ones_fraction=float(bits.mean()), tests=tests,
                passed=all(v[1] for v in tests.values()), source="numpy (demo)")


# ---------------------------------------------------------------- Trusted-node network
PATHS = [["Alice", "Relay 1", "Relay 2", "Bob"], ["Alice", "Relay 3", "Bob"]]


def run_network(n_bits=1024, noise=0.01, failed_relays=(), eve_links=(), compromised_relays=(),
                use_backup=True, key_bits=128, seed=None):
    """eve_links: e.g. ["Relay 1-Relay 2"] -> intercept-resend on that link.
    compromised_relays: relays that leak the key they handle (QBER cannot see this)."""
    r = _rng(seed)
    link_cache, attempts = {}, []
    for path in (PATHS if use_backup else PATHS[:1]):
        down = [x for x in path[1:-1] if x in failed_relays]
        links = []
        for u, v in zip(path[:-1], path[1:]):
            name = f"{u}-{v}"
            if name not in link_cache:
                res = run_bb84(n_bits, noise=noise, eve_prob=1.0 if name in eve_links else 0.0,
                               seed=int(r.integers(0, 2**31)))
                link_cache[name] = res
            res = link_cache[name]
            links.append(dict(link=name, qber=res["qber"], accepted=res["secure"] and res["key_length"] >= key_bits,
                              key_length=res["key_length"], sifted_length=res["sifted_length"],
                              errors=res["errors"], sample_size=res["sample_size"]))
        ok = not down and all(l["accepted"] for l in links)
        why = (f"relay down: {', '.join(down)}" if down else
               "link rejected (QBER too high): " + ", ".join(l["link"] for l in links if not l["accepted"])
               if not ok else "all links accepted")
        attempts.append(dict(path=path, links=links, ok=ok, reason=why))
        if ok:
            break
    good = next((a for a in attempts if a["ok"]), None)
    out = dict(attempts=attempts, delivered=good is not None, path=good["path"] if good else None,
               worst_qber=max(l["qber"] for a in attempts for l in a["links"]))
    if good:
        akey = r.integers(0, 2, key_bits)
        cur = akey.copy()
        trace = []
        for i, l in enumerate(good["links"]):                       # hop-by-hop re-encryption (XOR)
            lk = link_cache[l["link"]]["key_alice"][:key_bits]
            cipher = cur ^ lk
            trace.append(f"{l['link']}: key locked with link key, sent, unlocked")
            cur = cipher ^ lk
        out.update(alice_key=akey, bob_key=cur, key_match=bool((akey == cur).all()), trace=trace,
                   leaked_to=[x for x in good["path"][1:-1] if x in compromised_relays] or
                             good["path"][1:-1])
        out["leak_note"] = ("Relays see the key in plain form (trusted-node assumption). "
                            + ("COMPROMISED relay on path: key is leaked and QBER cannot detect it."
                               if any(x in compromised_relays for x in good["path"][1:-1]) else ""))
    return out


# ---------------------------------------------------------------- Cipher
def _kbytes(key_bits, n):
    bits = "".join(str(int(b)) for b in key_bits)
    seed = hashlib.sha256(bits.encode()).digest()
    out = b""
    c = 0
    while len(out) < n:
        out += hashlib.sha256(seed + c.to_bytes(4, "big")).digest()
        c += 1
    return out[:n]


def encrypt(message, key_bits, mode="XOR"):
    data = message.encode()
    if mode == "AES":
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        import os
        key = hashlib.sha256(_kbytes(key_bits, 32)).digest()
        nonce = os.urandom(12)
        return nonce + AESGCM(key).encrypt(nonce, data, None)
    ks = _kbytes(key_bits, len(data))
    return bytes(a ^ b for a, b in zip(data, ks))


def decrypt(cipher, key_bits, mode="XOR"):
    if mode == "AES":
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        key = hashlib.sha256(_kbytes(key_bits, 32)).digest()
        return AESGCM(key).decrypt(cipher[:12], cipher[12:], None).decode()
    ks = _kbytes(key_bits, len(cipher))
    return bytes(a ^ b for a, b in zip(cipher, ks)).decode()


# ---------------------------------------------------------------- Report
def make_report(results, threshold=QBER_THRESHOLD):
    """results: dict with any of qber, chsh_S, rng_passed, delivered, key_match, failed_relays, eve_links."""
    L = ["Q-SECURE AUTOMATIC SECURITY REPORT", "(Simulation, not real quantum hardware)", ""]
    q = results.get("qber")
    if q is not None:
        if q > threshold:
            L.append(f"QBER {q:.1%} > {threshold:.0%}: eavesdropping likely, discard key.")
        elif q > 0.05:
            L.append(f"QBER {q:.1%} is elevated but under {threshold:.0%}: noisy channel, "
                     f"key usable only after error correction and privacy amplification.")
        else:
            L.append(f"QBER {q:.1%} <= {threshold:.0%}: channel looks clean, key accepted.")
    S = results.get("chsh_S")
    if S is not None:
        L.append(f"CHSH S = {S:.2f} > 2: entanglement present, no attack detected." if S > 2
                 else f"CHSH S = {S:.2f} <= 2: entanglement broken, attack detected.")
    if results.get("rng_passed") is not None:
        L.append("QRNG: all statistical checks passed." if results["rng_passed"]
                 else "QRNG: one or more checks FAILED, do not use these bits as a key.")
    if results.get("failed_relays"):
        L.append("Relay failure: " + ", ".join(results["failed_relays"]) +
                 (" - key rerouted via backup path." if results.get("delivered")
                  else " - key could not reach Bob."))
    if results.get("eve_links"):
        L.append("Eve on link(s) " + ", ".join(results["eve_links"]) + ": link rejected." )
    if results.get("delivered") is not None:
        L.append("Key delivered to Bob." if results["delivered"] else "Key NOT delivered. Message blocked.")
    v = results.get("verdict")
    if v:
        L += ["", f"VERDICT: {v}"]
    L += ["", "Limitations: simulated channel, ideal detectors, trusted relays see the key."]
    return "\n".join(L)
