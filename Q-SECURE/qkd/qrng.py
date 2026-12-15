"""Quantum random number generator demo with 4 statistical tests (Member 2).

Runs on the Aer simulator, whose randomness is PSEUDO-random. The circuit is the
one a real quantum device would run, but this output is not true quantum randomness.

Tests follow NIST SP 800-22: frequency, block frequency, runs, approximate entropy.
A test passes when its p-value is at least 0.01.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from scipy.special import erfc, gammaincc

ALPHA = 0.01


def generate_bits(n_bits=10000, p_one=0.5, seed=None):
    """H + measure gives a fair bit. Any other p_one uses RY to make a biased source."""
    qc = QuantumCircuit(1, 1)
    if p_one == 0.5:
        qc.h(0)
    else:
        qc.ry(2 * np.arcsin(np.sqrt(p_one)), 0)
    qc.measure(0, 0)
    options = {} if seed is None else {"seed_simulator": seed}
    memory = AerSimulator().run(qc, shots=n_bits, memory=True, **options).result().get_memory()
    return np.array([int(m) for m in memory])


def frequency_test(bits):
    n = len(bits)
    s = abs(2 * int(bits.sum()) - n)
    return float(erfc(s / np.sqrt(2 * n)))


def block_frequency_test(bits, block=128):
    n_blocks = len(bits) // block
    ratios = bits[: n_blocks * block].reshape(n_blocks, block).mean(axis=1)
    chi2 = 4 * block * np.sum((ratios - 0.5) ** 2)
    return float(gammaincc(n_blocks / 2, chi2 / 2))


def runs_test(bits):
    n = len(bits)
    pi = bits.mean()
    if abs(pi - 0.5) >= 2 / np.sqrt(n):      # NIST precondition: frequency too far off
        return 0.0
    runs = 1 + int(np.sum(bits[1:] != bits[:-1]))
    expected = 2 * n * pi * (1 - pi)
    return float(erfc(abs(runs - expected) / (2 * np.sqrt(2 * n) * pi * (1 - pi))))


def approximate_entropy_test(bits, m=2):
    n = len(bits)

    def phi(size):
        padded = np.concatenate([bits, bits[: size - 1]])
        codes = sum(padded[i : i + n] << (size - 1 - i) for i in range(size))
        freq = np.bincount(codes, minlength=2**size) / n
        freq = freq[freq > 0]
        return np.sum(freq * np.log(freq))

    apen = phi(m) - phi(m + 1)
    chi2 = 2 * n * (np.log(2) - apen)
    return float(gammaincc(2 ** (m - 1), chi2 / 2))


def shannon_entropy(bits):
    """Entropy per bit from the 0/1 proportions (1.0 = perfectly balanced)."""
    p = bits.mean()
    if p in (0, 1):
        return 0.0
    return float(-p * np.log2(p) - (1 - p) * np.log2(1 - p))


def run_tests(bits):
    bits = np.asarray(bits, dtype=int)
    if len(bits) < 128:
        raise ValueError("need at least 128 bits")
    p_values = {
        "frequency": frequency_test(bits),
        "block_frequency": block_frequency_test(bits),
        "runs": runs_test(bits),
        "approximate_entropy": approximate_entropy_test(bits),
    }
    tests = {k: {"p_value": v, "passed": bool(v >= ALPHA)} for k, v in p_values.items()}
    return {
        "n_bits": int(len(bits)),
        "fraction_of_ones": float(bits.mean()),
        "shannon_entropy": shannon_entropy(bits),
        "tests": tests,
        "all_passed": all(t["passed"] for t in tests.values()),
    }


def run_qrng(n_bits=10000, p_one=0.5, seed=None):
    bits = generate_bits(n_bits, p_one, seed)
    result = run_tests(bits)
    result.update(protocol="QRNG", p_one=p_one, seed=seed, bits=bits.tolist())
    return result
