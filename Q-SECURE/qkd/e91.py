"""E91 entanglement-based QKD with a CHSH Bell test (Member 2).
Simulation on Qiskit Aer, not real hardware.

Each pair is prepared in |Phi+> = (|00> + |11>)/sqrt(2). Angles are measurement
directions on the Bloch sphere (X-Z plane), in degrees.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

ALICE_ANGLES = (0, 45, 90)
BOB_ANGLES = (45, 90, 135)
EVE_ANGLES = (0, 45, 90, 135)
QBER_THRESHOLD = 0.11
CHSH_CLASSICAL_LIMIT = 2.0


def _circuit(a_angle, b_angle, eve_angle):
    """eve_angle -1 = no Eve. Classical bits: 0 = Alice, 1 = Bob, 2 = Eve."""
    qc = QuantumCircuit(2, 3)
    qc.h(0)
    qc.cx(0, 1)
    if eve_angle >= 0:                       # Eve measures Bob's qubit and resends it
        qc.ry(-np.radians(eve_angle), 1)
        qc.measure(1, 2)
        qc.ry(np.radians(eve_angle), 1)
    qc.ry(-np.radians(a_angle), 0)
    qc.ry(-np.radians(b_angle), 1)
    qc.measure(0, 0)
    qc.measure(1, 1)
    return qc


def run_e91(n_pairs=4000, noise=0.0, eve_fraction=0.0, sample_fraction=0.5, seed=None):
    """Run E91 once. Parameters mean the same as in run_b92."""
    rng = np.random.default_rng(seed)
    a = rng.choice(ALICE_ANGLES, n_pairs)
    b = rng.choice(BOB_ANGLES, n_pairs)
    e = np.where(rng.random(n_pairs) < eve_fraction, rng.choice(EVE_ANGLES, n_pairs), -1)

    keys, inverse = np.unique(np.stack([a, b, e], axis=1), axis=0, return_inverse=True)
    inverse = inverse.ravel()
    sim = AerSimulator()
    ra = np.zeros(n_pairs, dtype=int)
    rb = np.zeros(n_pairs, dtype=int)
    for i, (x, y, z) in enumerate(keys):
        idx = np.flatnonzero(inverse == i)
        memory = sim.run(_circuit(x, y, z), shots=len(idx), memory=True,
                         seed_simulator=int(rng.integers(2**31))).result().get_memory()
        ra[idx] = [int(m[-1]) for m in memory]   # rightmost char = classical bit 0
        rb[idx] = [int(m[-2]) for m in memory]

    rb ^= (rng.random(n_pairs) < noise).astype(int)

    # CHSH: S = E(0,45) - E(0,135) + E(90,45) + E(90,135)
    product = (1 - 2 * ra) * (1 - 2 * rb)
    correlations, counts, s_value, enough = {}, {}, 0.0, True
    for x, y, sign in ((0, 45, 1), (0, 135, -1), (90, 45, 1), (90, 135, 1)):
        mask = (a == x) & (b == y)
        counts[f"{x},{y}"] = int(mask.sum())
        if not mask.any():
            enough = False
            continue
        value = float(product[mask].mean())
        correlations[f"{x},{y}"] = value
        s_value += sign * value
    s_value = s_value if enough else 0.0

    positions = np.flatnonzero(a == b)            # matching angles -> key
    errors = ra[positions] != rb[positions]
    n_sample = int(round(len(positions) * sample_fraction))
    sample = np.zeros(len(positions), dtype=bool)
    sample[rng.choice(len(positions), n_sample, replace=False)] = True
    qber = float(errors[sample].mean()) if n_sample else 0.0
    secure = n_sample > 0 and s_value > CHSH_CLASSICAL_LIMIT and qber <= QBER_THRESHOLD

    return {
        "protocol": "E91",
        "n_pairs": n_pairs,
        "noise": noise,
        "eve_fraction": eve_fraction,
        "seed": seed,
        "sifted_length": int(len(positions)),
        "sifted_fraction": len(positions) / n_pairs if n_pairs else 0.0,
        "sample_size": n_sample,
        "errors_in_sample": int(errors[sample].sum()),
        "qber": qber,
        "chsh_s": float(s_value),
        "correlations": correlations,
        "chsh_counts": counts,
        "bell_violated": bool(s_value > CHSH_CLASSICAL_LIMIT),
        "secure": bool(secure),
        "alice_key": ra[positions][~sample].tolist() if secure else [],
        "bob_key": rb[positions][~sample].tolist() if secure else [],
        "table": [
            {"alice_angle": int(a[i]), "bob_angle": int(b[i]),
             "eve_angle": None if e[i] < 0 else int(e[i]),
             "alice_result": int(ra[i]), "bob_result": int(rb[i]),
             "used_for": "key" if a[i] == b[i]
                         else "CHSH" if a[i] in (0, 90) and b[i] in (45, 135)
                         else "discarded"}
            for i in range(min(20, n_pairs))
        ],
    }
