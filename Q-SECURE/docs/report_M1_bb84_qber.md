# BB84 + QBER (Member 1)

**Type of output: software SIMULATION. No quantum hardware or optical setup was used.**

## Objective
Implement BB84 end to end and measure how channel noise and intercept-resend eavesdropping change the QBER and the usable key.

## Setup
Python 3.12.3, NumPy 2.5.4, Matplotlib 3.11.2. Cross-check: Qiskit 2.6.3, Qiskit Aer 0.18.4.
4000 qubits per run, 30 seeded runs per sweep point, 25% of sifted bits disclosed for QBER estimation.

## Protocol
1. Alice draws random bits and bases (+ or x).
2. Eve, on a chosen fraction f of qubits, measures in a random basis and re-sends her result.
3. Bob measures in random bases; channel noise then flips each bit with probability p.
4. Sifting keeps positions where Alice's and Bob's bases match.
5. A random sample estimates QBER and is discarded. Abort if QBER > 11%.
6. Cascade error correction (4 passes), then a 64-bit SHA-256 confirmation tag.
7. Toeplitz-hash privacy amplification.

## Theory
QBER = p + f/4 - pf/2

## Validation (200,000 qubits)
Automated tests confirm: 0% error with no Eve or noise; about 25% with full Eve; about 50% of bits survive sifting; noisy/Eve combinations match the formula within 0.5 points; accepted keys are identical over 100 noisy seeds.
Qiskit circuit check (sifted basis): QBER 0.0% without Eve, 24.8% with full Eve.

## Results
- QBER rises linearly with both noise and Eve fraction (qber_vs_noise.png, qber_vs_eve.png).
- Without noise, the mean QBER reaches 11% at about f = 44%.
- Mean final key falls from about 1324 bits (no noise) to 526 bits (4%) and 25 bits (8%); none at 9% or above (final_key_vs_noise.png).
- At 2% noise, a 25-bit sample aborted full-Eve runs 98% of the time (300 trials). At 30% Eve the true QBER (about 9%) is below the limit, so larger samples abort LESS often (detection_vs_sample.png).

## Interpretation: noise versus Eve
The two are separable here only because the simulator controls them. From QBER alone, real users cannot tell them apart, so all errors are conservatively attributed to Eve. A QBER below 11% does not mean nobody listened; privacy amplification is what removes Eve's partial information.

## Assumptions and simplifications
- Ideal single-photon source and detectors; no photon loss, dark counts or multi-photon attacks.
- Independent symmetric bit-flip noise; intercept-resend is the only attack.
- Public classical channel is assumed authenticated.
- NumPy pseudo-random generator with seeds, for reproducibility. Not cryptographically secure.
- Key length uses asymptotic 1 - h(Q) with a one-standard-error allowance. This is NOT a finite-key security proof. The 11% figure is an asymptotic bound, and this implementation stops producing key earlier (about 9% noise at this block size).

## Reproduce
`pip install -r requirements.txt`, then `python test_bb84.py`, `python qber_study.py`, `python crosscheck_qiskit.py`.
