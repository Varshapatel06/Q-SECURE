"""Secure-message application: a QKD key feeds a classical symmetric cipher. Owner: M3.

Two ciphers:
  * One-time pad (XOR): information-theoretically secure IF the key is truly random, as long as the
    message, and used once. Needs 8 key bits per message byte.
  * AES-256-GCM: the QKD key (>= 128 bits) is hashed with SHA-256 into an AES key. Standard practice when
    the QKD key is shorter than the message; secure only computationally.
"""
from __future__ import annotations

import hashlib
import os
from typing import Optional

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from qkd.bb84 import run_bb84
from qkd.common import QBER_THRESHOLD, bits_to_str, bytes_to_bits

SCENARIOS = {
    "hospital": ("City Hospital (Alice)", "Rural Clinic (Bob)",
                 "PATIENT: R. Sharma | ID 4471 | Blood group O+ | HbA1c 7.9% | Plan: increase metformin to 1000 mg."),
    "bank": ("Bank HQ (Alice)", "Branch Office (Bob)",
             "TRANSFER ORDER #88123: INR 4,50,000 from A/C ****2231 to A/C ****9087. Authorised by: Ops-2."),
    "exam": ("University Exam Cell (Alice)", "Exam Centre 12 (Bob)",
             "PAPER CODE BACSE350 | Q1: Explain double spending. Q2: Draw a Merkle tree for 4 transactions."),
}


def bits_to_bytes(bits: str) -> bytes:
    bits = bits[: len(bits) // 8 * 8]
    return int(bits, 2).to_bytes(len(bits) // 8, "big") if bits else b""


def otp_encrypt(message: str, key_bits: str) -> bytes:
    data = message.encode("utf-8")
    need = 8 * len(data)
    if len(key_bits) < need:
        raise ValueError(f"one-time pad needs {need} key bits, only {len(key_bits)} available")
    key = bits_to_bytes(key_bits[:need])
    return bytes(d ^ k for d, k in zip(data, key))


def otp_decrypt(cipher: bytes, key_bits: str) -> str:
    key = bits_to_bytes(key_bits[: 8 * len(cipher)])
    return bytes(c ^ k for c, k in zip(cipher, key)).decode("utf-8", errors="replace")


def aes_key(key_bits: str) -> bytes:
    if len(key_bits) < 128:
        raise ValueError(f"AES needs at least 128 QKD key bits, only {len(key_bits)} available")
    return hashlib.sha256(key_bits.encode()).digest()


def aes_encrypt(message: str, key_bits: str, nonce: Optional[bytes] = None) -> tuple[bytes, bytes]:
    nonce = nonce or os.urandom(12)
    return nonce, AESGCM(aes_key(key_bits)).encrypt(nonce, message.encode("utf-8"), None)


def aes_decrypt(nonce: bytes, cipher: bytes, key_bits: str) -> str:
    return AESGCM(aes_key(key_bits)).decrypt(nonce, cipher, None).decode("utf-8")   # raises if key/ciphertext wrong


def key_bits_needed(message: str, cipher: str = "otp") -> int:
    return 8 * len(message.encode("utf-8")) if cipher == "otp" else 256


def _qkd(need: int, noise: float, eve: float, seed: Optional[int]) -> tuple[dict, int]:
    """M1's BB84; grows the number of qubits until the final key is long enough (max 4 tries)."""
    n = max(6000, need * 8)
    for attempt in range(4):
        r = run_bb84(n=n, noise=noise, eve_fraction=eve, seed=None if seed is None else seed + attempt)
        out = {"qber": r.qber if r.qber is not None else 1.0, "status": r.status, "secure": r.status == "SAFE",
               "sifted_len": r.sifted_length, "checked": r.sample_size, "n": n,
               "key_alice": bytes_to_bits(r.final_key), "key_bob": bytes_to_bits(r.bob_key),
               "raw_alice": bits_to_str(r.raw_alice) if r.raw_alice is not None else "",
               "raw_bob": bits_to_str(r.raw_bob) if r.raw_bob is not None else "", "leaked_bits": r.leaked_bits}
        if r.status == "ABORT_MISMATCH":          # confirmation check caught a leftover error: new session
            continue
        if r.status != "SAFE" or len(out["key_alice"]) >= need:
            return out, n
        n *= 2
    return out, n


def secure_send(message: str, cipher: str = "otp", noise: float = 0.0, eve: float = 0.0,
                seed: Optional[int] = None, reconcile: bool = True) -> dict:
    """End-to-end: BB84 key exchange -> QBER check -> (idealised) error correction -> encrypt -> decrypt.

    Returns a trace for the UI. If QBER >= threshold the key is discarded and NOTHING is sent.
    reconcile=True models error correction (e.g. Cascade) as ideal: Bob's key is corrected to Alice's.
    reconcile=False shows what happens without it: residual errors corrupt the decrypted message.
    """
    trace = []
    need = key_bits_needed(message, cipher)
    qkd, n = _qkd(need, noise, eve, seed)
    trace.append({"stage": "Key exchange (BB84)",
                  "detail": f"{n} qubits sent, {qkd['sifted_len']} kept after sifting, QBER {qkd['qber']:.1%} "
                            f"on {qkd['checked']} checked bits"})
    out = {"message": message, "cipher": cipher, "qkd": qkd, "trace": trace, "sent": False,
           "decrypted": None, "ciphertext_hex": None, "match": False}
    if qkd["status"] == "ABORT_QBER":
        trace.append({"stage": "Security check", "detail": f"QBER {qkd['qber']:.1%} > {QBER_THRESHOLD:.0%}: possible "
                      "eavesdropping. Key discarded, message NOT sent."})
        out["status"] = "aborted"
        return out
    if not qkd["secure"]:
        trace.append({"stage": "Security check", "detail": f"QBER {qkd['qber']:.1%}: {qkd['status']}, no secret key left "
                      "after error correction and privacy amplification. Message NOT sent."})
        out["status"] = "aborted"
        return out
    trace.append({"stage": "Security check", "detail": f"QBER {qkd['qber']:.1%} <= {QBER_THRESHOLD:.0%}: key accepted."})
    if reconcile:
        ka, kb = qkd["key_alice"], qkd["key_bob"]
        trace.append({"stage": "Error correction + privacy amplification",
                      "detail": f"Cascade fixed the errors ({qkd['leaked_bits']} parity bits disclosed), then hashing "
                                f"shortened the key to {len(ka)} secret bits."})
    else:
        ka, kb = qkd["raw_alice"], qkd["raw_bob"]
        resid = sum(x != y for x, y in zip(ka, kb))
        trace.append({"stage": "Error correction", "detail": f"Skipped: {resid} bit errors left in Bob's raw key."})
    try:
        if cipher == "otp":
            ct = otp_encrypt(message, ka)
            out["ciphertext_hex"] = ct.hex()
            trace.append({"stage": "Encrypt (one-time pad)", "detail": f"{len(ct)} bytes, used {8 * len(ct)} key bits once."})
            dec = otp_decrypt(ct, kb)
        else:
            nonce, ct = aes_encrypt(message, ka)
            out["ciphertext_hex"] = ct.hex()
            trace.append({"stage": "Encrypt (AES-256-GCM)", "detail": f"key = SHA-256 of {len(ka)} QKD bits, {len(ct)} bytes."})
            try:
                dec = aes_decrypt(nonce, ct, kb)
            except Exception:
                dec = None
    except ValueError as exc:
        trace.append({"stage": "Encrypt", "detail": f"Failed: {exc}"})
        out["status"] = "key_too_short"
        return out
    out.update(sent=True, decrypted=dec, match=dec == message,
               status="delivered" if dec == message else "corrupted")
    trace.append({"stage": "Bob decrypts", "detail": "Message matches the original." if dec == message else
                  "Decryption failed or garbled: keys did not match."})
    return out
