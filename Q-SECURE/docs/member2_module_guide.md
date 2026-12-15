# Member 2 module guide

## Setup
    pip install numpy scipy qiskit qiskit-aer pandas matplotlib pytest
    python -m pytest tests/test_b92.py tests/test_e91.py tests/test_qrng.py
    python scripts/run_member2.py        # rebuilds results/ (about 1-2 minutes)

Tested with Python 3.12.3, qiskit 2.6.3, qiskit-aer 0.18.4, numpy 2.5.4.
Everything is a **simulation**, not real quantum hardware.
Prerequisites for all modules: bits, probability, and measuring a qubit in a basis.

## B92
**Objective:** share a key using two non-orthogonal states.
**Learning outcome:** explain why only some results are conclusive and how Eve shows up.
**Sample:** `run_b92(1000, seed=42)` -> 250 sifted bits, QBER 0, accepted.
With `eve_fraction=1` -> 367 sifted bits, QBER 35.9%, rejected.
**Questions:** Why does a Z result of 0 tell Bob nothing? Why does Eve raise the number
of kept bits?
**Guide:** expect about 25% kept and 0% errors on a clean channel.

## E91
**Objective:** share a key from entangled pairs and check them with a Bell test.
**Learning outcome:** read the CHSH value S and say what S > 2 means.
**Sample:** `run_e91(4000, seed=42)` -> 874 sifted bits, S = 2.75, accepted.
With `eve_fraction=1` -> S = 1.45, QBER 23.3%, rejected.
**Questions:** Why are some angle pairs thrown away? Set Eve to 0.3: is she detected?
**Guide:** S near 2.83 is ideal. S at or below 2 means no usable entanglement was shown.
S varies from run to run, so small samples can mislead.

## QRNG
**Objective:** produce random bits and check their quality.
**Learning outcome:** tell what each statistical test can and cannot catch.
**Sample:** `run_qrng(10000, seed=42)` passes all 4; with `p_one=0.7` fails all 4.
**Questions:** Does 010101... pass the frequency test? Is it random?
**Guide:** p-value >= 0.01 is a pass. An occasional failure of a fair source is normal.

## For Member 4 (app)
    from qkd.b92 import run_b92     # (n_bits, noise, eve_fraction, sample_fraction, seed)
    from qkd.e91 import run_e91     # (n_pairs, noise, eve_fraction, sample_fraction, seed)
    from qkd.qrng import run_qrng   # (n_bits, p_one, seed)
Each returns a dict. B92/E91: `qber`, `sifted_length`, `secure`, `alice_key`, `bob_key`,
`table` (first 20 rows); E91 also `chsh_s`, `correlations`. QRNG: `tests`, `all_passed`,
`shannon_entropy`, `bits`. Sliders for Eve and noise are fractions from 0 to 1.
Add `scipy` to requirements.txt.
