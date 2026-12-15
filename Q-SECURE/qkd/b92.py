"""B92 two-state QKD protocol (Member 2). Simulation on Qiskit Aer, not real hardware.

Alice: bit 0 -> |0>, bit 1 -> |+>.
Bob:   measures in a random basis (Z or X) and keeps only "sure" results:
       Z basis gives 1   -> the state cannot have been |0>, so bit = 1
       X basis gives |-> -> the state cannot have been |+>, so bit = 0
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

QBER_THRESHOLD = 0.11  # project-wide demo limit (derived for BB84, see report)


def _circuit(bit, eve_basis, bob_basis):
    """One qubit. Basis 0 = Z, 1 = X, eve_basis -1 = no Eve."""
    qc = QuantumCircuit(1, 2)
    if bit:
        qc.h(0)
    if eve_basis >= 0:            # intercept-resend: measure, state collapses, send on
        if eve_basis:
            qc.h(0)
        qc.measure(0, 0)
        if eve_basis:
            qc.h(0)
    if bob_basis:
        qc.h(0)
    qc.measure(0, 1)
    return qc


def run_b92(n_bits=1000, noise=0.0, eve_fraction=0.0, sample_fraction=0.5, seed=None):
    """Run B92 once.

    noise           probability that Bob's measured result is flipped
    eve_fraction    fraction of qubits Eve intercepts (0 to 1)
    sample_fraction fraction of sifted bits revealed to estimate the QBER
    """
    rng = np.random.default_rng(seed)
    alice = rng.integers(0, 2, n_bits)
    bob_basis = rng.integers(0, 2, n_bits)
    eve_basis = np.where(rng.random(n_bits) < eve_fraction, rng.integers(0, 2, n_bits), -1)

    # Run each distinct circuit once, with one shot per qubit that needs it
    combos = np.stack([alice, eve_basis, bob_basis], axis=1)
    keys, inverse = np.unique(combos, axis=0, return_inverse=True)
    inverse = inverse.ravel()
    sim = AerSimulator()
    outcome = np.zeros(n_bits, dtype=int)
    for i, (a, e, b) in enumerate(keys):
        idx = np.flatnonzero(inverse == i)
        memory = sim.run(_circuit(a, e, b), shots=len(idx), memory=True,
                         seed_simulator=int(rng.integers(2**31))).result().get_memory()
        outcome[idx] = [int(m[0]) for m in memory]   # leftmost char = Bob's bit

    outcome ^= (rng.random(n_bits) < noise).astype(int)

    conclusive = outcome == 1
    bob_bit = np.where(bob_basis == 0, 1, 0)
    positions = np.flatnonzero(conclusive)
    errors = alice[positions] != bob_bit[positions]

    n_sample = int(round(len(positions) * sample_fraction))
    sample = np.zeros(len(positions), dtype=bool)
    sample[rng.choice(len(positions), n_sample, replace=False)] = True
    qber = float(errors[sample].mean()) if n_sample else 0.0
    secure = n_sample > 0 and qber <= QBER_THRESHOLD

    return {
        "protocol": "B92",
        "n_bits": n_bits,
        "noise": noise,
        "eve_fraction": eve_fraction,
        "seed": seed,
        "sifted_length": int(len(positions)),
        "sifted_fraction": len(positions) / n_bits if n_bits else 0.0,
        "sample_size": n_sample,
        "errors_in_sample": int(errors[sample].sum()),
        "qber": qber,
        "secure": bool(secure),
        "alice_key": alice[positions][~sample].tolist() if secure else [],
        "bob_key": bob_bit[positions][~sample].tolist() if secure else [],
        "table": [                      # first 20 qubits, for the app
            {"alice_bit": int(alice[i]),
             "sent_state": "|+>" if alice[i] else "|0>",
             "eve": "-" if eve_basis[i] < 0 else "ZX"[eve_basis[i]],
             "bob_basis": "ZX"[bob_basis[i]],
             "bob_result": int(outcome[i]),
             "kept": bool(conclusive[i]),
             "bob_bit": int(bob_bit[i]) if conclusive[i] else None}
            for i in range(min(20, n_bits))
        ],
    }
