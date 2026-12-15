"""Shared result format for ALL protocols (BB84, B92, E91, trusted nodes).
SIMULATION ONLY - no quantum hardware."""
from dataclasses import dataclass, field, asdict
import csv, os
import numpy as np

QBER_LIMIT = 0.11   # Shor-Preskill asymptotic bound for BB84

@dataclass
class Result:
    protocol: str                 # "BB84", "B92", "E91"
    n_sent: int
    noise: float = 0.0            # channel bit-flip probability
    eve_fraction: float = 0.0     # fraction of qubits intercepted
    seed: int | None = None
    sifted_length: int = 0
    sample_size: int = 0          # bits disclosed to estimate QBER
    qber: float | None = None     # estimate from the sample (what users see)
    true_qber: float | None = None  # over whole sifted key (analysis only)
    chsh_s: float | None = None   # E91 only
    leaked_bits: int = 0          # parity bits disclosed in error correction
    final_key_length: int = 0
    status: str = "ABORT"         # SAFE | ABORT_QBER | ABORT_NO_KEY | ABORT_MISMATCH
    final_key: bytes = b""        # use this for encryption (empty if aborted)
    bob_key: bytes = b""
    trace: list = field(default_factory=list)  # first N qubits, for the UI table
    raw_alice: object = None      # sifted key after the QBER sample, before error correction
    raw_bob: object = None

    def row(self) -> dict:
        """Flat dict without keys/trace - safe to log or save."""
        d = asdict(self)
        for k in ("final_key", "bob_key", "trace", "raw_alice", "raw_bob"):
            d.pop(k)
        return d

def save_csv(path: str, rows: list[dict]) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

def bits_to_bytes(bits: np.ndarray) -> bytes:
    """Whole bytes only; leftover bits are dropped."""
    n = len(bits) // 8 * 8
    return np.packbits(bits[:n]).tobytes()


# ---- shared helpers used by the network / cipher / report modules (added at integration) ----
from typing import Any, Optional  # noqa: E402

LABEL = "Simulation (NumPy + Qiskit Aer). Not quantum hardware."
QBER_THRESHOLD = QBER_LIMIT


def rng(seed: Optional[int]) -> np.random.Generator:
    return np.random.default_rng(seed)


def bits_to_str(arr) -> str:
    return "".join(str(int(b)) for b in arr)


def bytes_to_bits(data: bytes) -> str:
    return "".join(f"{b:08b}" for b in data)


def binary_entropy(q: float) -> float:
    import math
    if q <= 0 or q >= 1:
        return 0.0
    return -q * math.log2(q) - (1 - q) * math.log2(1 - q)


def key_rate(q: float) -> float:
    """Asymptotic secret fraction of the sifted key for BB84: max(0, 1 - 2 h(q))."""
    return max(0.0, 1.0 - 2.0 * binary_entropy(q))
