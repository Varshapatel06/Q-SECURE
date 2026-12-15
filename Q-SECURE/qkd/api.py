"""Integration layer: the website's function names -> each member's real code.

The Streamlit app (M4) calls these names with these arguments (see docs/INTERFACE.md).
Each function calls the team's real implementation and converts its output to the
format the app expects. No protocol logic lives here.

    run_bb84, qber_sweep        -> M1  qkd/bb84.py (BB84 + Cascade + privacy amplification)
    run_b92, run_e91, run_qrng  -> M2  qkd/b92.py, qkd/e91.py, qkd/qrng.py (Qiskit Aer circuits)
    run_network, encrypt,
    decrypt, make_report        -> M3  qkd/network.py, qkd/cipher.py, qkd/report.py
"""
from __future__ import annotations

import hashlib

import numpy as np

from qkd import b92 as m2_b92
from qkd import e91 as m2_e91
from qkd import qrng as m2_qrng
from qkd.bb84 import run_bb84 as m1_run_bb84
from qkd.cipher import aes_decrypt, aes_encrypt, otp_decrypt, otp_encrypt
from qkd.common import QBER_THRESHOLD, bits_to_str, bytes_to_bits
from qkd.network import simulate_network
from qkd.report import security_report

_SYM = {"+": 0, "x": 1, "×": 1}


def _arr(bits) -> np.ndarray:
    return np.array([int(b) for b in bits], dtype=int)


# ---------------------------------------------------------------- M1: BB84 + QBER
def run_bb84(n_bits=500, noise=0.0, eve_prob=0.0, seed=None, sample_frac=0.25):
    r = m1_run_bb84(n=n_bits, noise=noise, eve_fraction=eve_prob, sample_fraction=sample_frac, seed=seed)
    tr = r.trace
    qber = r.qber if r.qber is not None else 0.0
    key_a = bytes_to_bits(r.final_key) if r.status == "SAFE" else (bits_to_str(r.raw_alice) if r.raw_alice is not None else "")
    key_b = bytes_to_bits(r.bob_key) if r.status == "SAFE" else (bits_to_str(r.raw_bob) if r.raw_bob is not None else "")
    return dict(
        protocol="BB84", n_bits=n_bits, noise=noise, eve_prob=eve_prob, status=r.status,
        alice_bits=np.array([t["alice_bit"] for t in tr]), alice_bases=np.array([_SYM[t["alice_basis"]] for t in tr]),
        eve_active=np.array([t["eve_basis"] != "-" for t in tr]),
        bob_bases=np.array([_SYM[t["bob_basis"]] for t in tr]), bob_bits=np.array([t["bob_bit"] for t in tr]),
        match=np.array([t["kept"] for t in tr]),
        sifted_length=r.sifted_length, sample_size=r.sample_size, errors=int(round(qber * r.sample_size)),
        qber=qber, true_qber=r.true_qber, leaked_bits=r.leaked_bits,
        key_alice=_arr(key_a), key_bob=_arr(key_b), key_length=r.final_key_length if r.status == "SAFE" else 0,
        secure=r.status == "SAFE",
    )


def qber_sweep(kind="noise", values=None, n_bits=1000, repeats=30, noise=0.0, eve_prob=0.0, seed=0):
    values = np.linspace(0, 0.3 if kind == "noise" else 1.0, 11) if values is None else values
    rows = []
    for i, v in enumerate(values):
        for rep in range(repeats):
            kw = dict(noise=float(v), eve_fraction=eve_prob) if kind == "noise" else dict(noise=noise, eve_fraction=float(v))
            r = m1_run_bb84(n=n_bits, seed=seed + i * 1000 + rep, postprocess=False, **kw)
            rows.append(dict(setting=float(v), run=rep, qber=r.qber or 0.0, sifted=r.sifted_length))
    return rows


# ---------------------------------------------------------------- M2: B92, E91, QRNG
def run_b92(n_bits=500, noise=0.0, eve_prob=0.0, seed=None, sample_frac=0.5):
    r = m2_b92.run_b92(n_bits=n_bits, noise=noise, eve_fraction=eve_prob, sample_fraction=sample_frac, seed=seed)
    ka, kb = _arr(r["alice_key"]), _arr(r["bob_key"])
    return dict(r, n_bits=n_bits, kept_fraction=r["sifted_fraction"], errors=r["errors_in_sample"],
                key_alice=ka, key_bob=kb, key_length=len(ka))


def run_e91(n_pairs=3000, noise=0.0, eve_prob=0.0, seed=None):
    r = m2_e91.run_e91(n_pairs=n_pairs, noise=noise, eve_fraction=eve_prob, seed=seed)
    # 3x3 grid: Alice 0/45/90 x Bob 45/90/135. M2 measures the 4 CHSH pairs; the two key pairs
    # (45,45) and (90,90) have E = 1 - 2*error rate; the rest are not measured (blank).
    A, B = m2_e91.ALICE_ANGLES, m2_e91.BOB_ANGLES
    grid = np.full((3, 3), np.nan)
    for k, v in r["correlations"].items():
        x, y = (int(t) for t in k.split(","))
        grid[A.index(x), B.index(y)] = v
    e_key = 1 - 2 * r["qber"]
    grid[A.index(45), B.index(45)] = e_key
    grid[A.index(90), B.index(90)] = e_key
    ka, kb = _arr(r["alice_key"]), _arr(r["bob_key"])
    return dict(r, chsh_S=r["chsh_s"], correlations=grid, entangled=r["bell_violated"],
                key_alice=ka, key_bob=kb, key_length=len(ka))


def run_qrng(n_bits=10000, bias=0.5, seed=None):
    r = m2_qrng.run_qrng(n_bits=n_bits, p_one=bias, seed=seed)
    tests = {k.replace("_", " ").capitalize() + " (p-value)": (v["p_value"], v["passed"]) for k, v in r["tests"].items()}
    tests["Shannon entropy (bits/bit)"] = (r["shannon_entropy"], r["shannon_entropy"] >= 0.99)
    return dict(bits=np.array(r["bits"], dtype=int), ones_fraction=r["fraction_of_ones"], tests=tests,
                passed=r["all_passed"], source="Qiskit Aer: Hadamard + measurement (simulated)")


# ---------------------------------------------------------------- M3: network, cipher, report
_REL = {"Relay 1": "R1", "Relay 2": "R2", "Relay 3": "R3"}
_INV = {v: k for k, v in _REL.items()}


def _to_m3_link(name: str) -> str:
    return "-".join(_REL.get(p, p) for p in name.split("-"))


def _to_app_link(name: str) -> str:
    return "-".join(_INV.get(p, p) for p in name.split("-"))


def run_network(n_bits=2500, noise=0.01, failed_relays=(), eve_links=(), compromised_relays=(),
                use_backup=True, key_bits=128, seed=None):
    kw = dict(key_len=key_bits, noise=noise, eve_links={_to_m3_link(x) for x in eve_links},
              disabled={_REL.get(x, x) for x in failed_relays},
              compromised={_REL.get(x, x) for x in compromised_relays}, seed=seed)
    # The main route (Alice-R1-R2-Bob) is always tried first; the backup via R3 only if the main route fails.
    r = simulate_network("chain", **kw)
    if use_backup and not r["path"]:
        r = simulate_network("mesh", **kw)
    rows = {ln["link"]: ln for ln in r["links"]}

    def attempt(path):
        links, down = [], [_INV.get(n, n) for n in path[1:-1] if n in r["params"]["disabled"]]
        for u, v in zip(path[:-1], path[1:]):
            ln = rows.get(f"{u}-{v}") or rows.get(f"{v}-{u}")
            links.append(dict(link=_to_app_link(ln["link"]), qber=ln["qber"] if ln["qber"] is not None else 0.0,
                              accepted=ln["status"] == "ok", key_length=ln["key_bits"], sifted_length=ln["sifted_len"],
                              errors=ln["errors"], sample_size=ln["checked"], status=ln["status"]))
        ok = not down and all(x["accepted"] for x in links)
        why = (f"relay down: {', '.join(down)}" if down else "all links accepted" if ok else
               "link rejected: " + ", ".join(f"{x['link']} ({x['status']})" for x in links if not x["accepted"]))
        return dict(path=[_INV.get(n, n) for n in path], links=links, ok=ok, reason=why)

    attempts = [attempt(["Alice", "R1", "R2", "Bob"])]
    if use_backup and not attempts[0]["ok"]:
        attempts.append(attempt(["Alice", "R3", "Bob"]))
    qbers = [x["qber"] for a in attempts for x in a["links"]]
    out = dict(attempts=attempts, delivered=r["delivered"], path=[_INV.get(n, n) for n in r["path"]] if r["path"] else None,
               worst_qber=max(qbers) if qbers else 0.0, status=r["status"], reason=r["reason"],
               leaked_to=[_INV.get(n, n) for n in r["leaked_to"]])
    if r["path"]:
        out.update(alice_key=_arr(r["session_key"]), bob_key=_arr(r["bob_key"]), key_match=r["delivered"],
                   trace=[f"{h['hop'].replace('R1', 'Relay 1').replace('R2', 'Relay 2').replace('R3', 'Relay 3')}: "
                          f"{h['action'].replace('R1', 'Relay 1').replace('R2', 'Relay 2').replace('R3', 'Relay 3')}"
                          for h in r["hops"]],
                   leak_note=("Relays see the key in plain form (trusted-node assumption). "
                              + ("COMPROMISED relay on the path: the key is leaked and QBER cannot detect it."
                                 if r["leaked_to"] else "")))
    return out


def _bits(key_bits) -> str:
    return bits_to_str(key_bits) if not isinstance(key_bits, str) else key_bits


def _expand(key: str, n_bytes: int) -> str:
    """Stretch a short QKD key with SHA-256 (counter mode) when it is shorter than the message.
    This is a stream cipher, NOT a one-time pad; the app labels it that way."""
    seed, out, c = hashlib.sha256(key.encode()).digest(), b"", 0
    while len(out) < n_bytes:
        out += hashlib.sha256(seed + c.to_bytes(4, "big")).digest()
        c += 1
    return bytes_to_bits(out[:n_bytes])


def encrypt(message, key_bits, mode="XOR"):
    key = _bits(key_bits)
    if mode == "AES":
        nonce, ct = aes_encrypt(message, key if len(key) >= 128 else _expand(key, 32))
        return nonce + ct
    need = 8 * len(message.encode("utf-8"))
    return otp_encrypt(message, key if len(key) >= need else _expand(key, need // 8))


def decrypt(cipher, key_bits, mode="XOR"):
    key = _bits(key_bits)
    if mode == "AES":
        return aes_decrypt(cipher[:12], cipher[12:], key if len(key) >= 128 else _expand(key, 32))
    need = 8 * len(cipher)
    return otp_decrypt(cipher, key if len(key) >= need else _expand(key, need // 8))


def make_report(results, threshold=QBER_THRESHOLD):
    """Text report for the Arena, built from M3's rule-based security_report()."""
    L = ["Q-SECURE AUTOMATIC SECURITY REPORT", "(Simulation, not real quantum hardware)", ""]
    verdicts = []
    if results.get("qber") is not None:
        rep = security_report({"protocol": "BB84", "qber": float(results["qber"]),
                               "checked": results.get("sample_size"), "sifted_len": results.get("sifted_length"),
                               "n_sent": results.get("n_bits"),
                               "params": {"noise": results.get("noise", 0), "eve": results.get("eve", 0)}})
        verdicts.append(rep["verdict"])
        L += ["QBER analysis:"] + [f"  - {x}" for x in rep["findings"]]
        L += ["Recommendations:"] + [f"  - {x}" for x in rep["recommendations"]]
    if results.get("chsh_S") is not None:
        rep = security_report({"protocol": "E91", "qber": results.get("e91_qber", 0.0), "chsh_s": results["chsh_S"]})
        verdicts.append(rep["verdict"])
        L += ["", "Entanglement (E91):"] + [f"  - {x}" for x in rep["findings"]]
    if results.get("rng_passed") is not None:
        L += ["", "QRNG: all statistical checks passed." if results["rng_passed"]
              else "QRNG: one or more checks FAILED, do not use these bits as key material."]
        if not results["rng_passed"]:
            verdicts.append("WARNING")
    if results.get("failed_relays"):
        L.append("Relay failure: " + ", ".join(results["failed_relays"]) +
                 (" - key rerouted via backup path." if results.get("delivered") else " - key could not reach Bob."))
    if results.get("eve_links"):
        L.append("Eve on link(s) " + ", ".join(results["eve_links"]) + ": QBER check rejects the link.")
    if results.get("leaked_to"):
        L.append("Compromised relay(s) " + ", ".join(results["leaked_to"]) + " saw the key: QKD cannot detect this.")
        verdicts.append("ATTACK")
    if results.get("delivered") is not None:
        L.append("Key delivered to Bob." if results["delivered"] else "Key NOT delivered. Message blocked.")
    v = results.get("verdict") or ("ATTACK" if "ATTACK" in verdicts else "WARNING" if "WARNING" in verdicts else "SAFE")
    L += ["", f"VERDICT: {v}", "",
          "Limitations: simulated channel and detectors, intercept-resend Eve only, trusted relays see the key,",
          "finite-sample QBER estimate."]
    return "\n".join(L)
