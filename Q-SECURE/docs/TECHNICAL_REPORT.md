# Q-SECURE technical report

**Type of output: software SIMULATION (Python 3.12, NumPy, Qiskit 2.6 / Qiskit Aer 0.18).
No quantum hardware or optical setup was used.** Every random experiment is seeded and repeated
(30 runs per setting unless stated). Raw data is in `results/`, figures in `figures/` and `results/`.
Detailed per-member reports: `report_M1_bb84_qber.md`, `report_M2_b92_e91_qrng.md`, `report_M3_network_app.md`.

## Abstract
Q-SECURE is an interactive lab that makes the QKD workflow observable: Alice's preparation → channel and a
possible eavesdropper → Bob's measurement → basis comparison → sifting → QBER security check → error
correction and privacy amplification → use of the key to encrypt a real message. It covers BB84, B92, E91,
a quantum random number generator, a systematic QBER study and a trusted-node network, plus an Attack &
Defence Arena that compares scenarios and writes an automatic security report.

## 1. BB84 + QBER analysis (M1) · `qkd/bb84.py`, `qkd/postprocess.py`, `qkd/qber_study.py`
**Steps:** random bits and bases → optional intercept-resend Eve on a fraction f → Bob's random bases →
bit-flip noise p → sifting → QBER on a 25% sample (discarded) → abort if QBER > 11% → **Cascade error
correction (4 passes)** → 64-bit SHA-256 confirmation (a mismatch discards the key) → **Toeplitz-hash privacy
amplification**. Theory: QBER = p + f/4 − pf/2.
**Parameters:** 4000 qubits per run, 30 seeded runs per point; validation on 200,000 qubits.

| Check | Expected | Measured |
|---|---|---|
| No Eve, no noise | 0% | 0% |
| Full intercept-resend | 25% | ≈ 25% (Qiskit circuit cross-check: 24.8%) |
| Bits kept by sifting | ≈ 50% | ≈ 50% |
| Noise / Eve mixes | formula | within 0.5 points |

**Results:** QBER rises linearly with noise and with Eve's fraction (`figures/qber_vs_noise.png`,
`figures/qber_vs_eve.png`); with no noise the mean QBER reaches 11% at f ≈ 44%. The final secret key falls from
≈ 1324 bits (no noise) to 526 (4%) and 25 (8%), and none at ≥ 9% (`figures/final_key_vs_noise.png`).
**Interpretation:** QBER cannot tell noise from Eve, so all errors are conservatively attributed to Eve; a QBER
below 11% does not mean nobody listened, which is why privacy amplification is applied.

## 2. B92 (M2) · `qkd/b92.py` (Qiskit Aer circuits)
Two states (|0⟩ for 0, |+⟩ for 1); Bob keeps only conclusive results. 2000 qubits per run.

| Eve fraction | Bits kept | QBER |
|---|---|---|
| 0 | 24.9% | 0.0% |
| 0.5 | 31.3% | 20.2% |
| 1.0 | 37.6% | 33.8% |

**Compared with BB84:** half the kept bits (25% vs 50%), higher QBER under full attack (33% vs 25%), and noise p
becomes QBER 2p/(1+2p), so B92 crosses 11% at p ≈ 6%. A kept fraction above 25% is a second warning sign.

## 3. E91 (M2) · `qkd/e91.py` (Qiskit Aer circuits)
Entangled pairs; equal angles give key bits, four angle pairs give the CHSH value S. 4000 pairs per run.

| Eve fraction | S | QBER | Runs accepted |
|---|---|---|---|
| 0 | 2.83 | 0.0% | 100% |
| 0.4 | 2.28 | 10.0% | 80% |
| 0.6 | 1.96 | 14.7% | 0% |
| 1.0 | 1.42 | 24.8% | 0% |

**Interpretation:** without Eve S ≈ 2√2 (Bell inequality violated → entanglement present); full interception
drops S to ≈ 1.41. Partial attacks keep S above 2 up to ≈ 59% interception, so the QBER limit (≈ 44%) rejects
them earlier. E91 keys in this module are not error-corrected or privacy-amplified.

## 4. QRNG (M2) · `qkd/qrng.py`
One qubit, Hadamard gate, measurement, 10,000 times; a deliberately biased source (P(1) = 0.7) as control.
NIST SP 800-22-style tests, pass if p ≥ 0.01, 30 runs each.

| Test (passes / 30) | Fair | Biased |
|---|---|---|
| Frequency | 29 | 0 |
| Block frequency | 30 | 0 |
| Runs | 30 | 0 |
| Approximate entropy | 30 | 0 |
| Mean Shannon entropy per bit | 0.9999 | 0.880 |

The single fair failure is expected (≈ 1 in 100 at the 0.01 level).
**Important:** the simulator draws its measurement outcomes from a *pseudo-random* generator, so these bits model
quantum randomness but are **not** certified physical randomness and must not be used as real keys. Passing the
tests does not prove randomness; it only shows no detectable bias.

## 5. Trusted-node network + secure-message application (M3) · `qkd/network.py`, `qkd/cipher.py`, `qkd/report.py`
Each link runs M1's full BB84 pipeline (6000 qubits); the session key is forwarded hop by hop and every relay
sees it (trusted-node assumption). 30 runs per scenario (`results/network_summary.csv`, `message_runs.csv`).

| Network scenario | Result (30 runs) |
|---|---|
| Normal chain Alice–R1–R2–Bob | 30 delivered |
| Relay failed, no backup | 30 failed |
| Relay failed, mesh backup via R3 | 30 delivered (rerouted) |
| Eve on one link, mesh | 30 delivered (link rejected, rerouted) |
| Eve on the only route | 30 failed |
| Compromised relay | 30 delivered **but leaked**; every link's QBER looked normal |
| 6% noise on every link | 30 delivered |

| Secure message (hospital report) | Result (30 runs) |
|---|---|
| Clean / 5% noise, with error correction | 30 delivered, decrypted exactly |
| 5% noise, error correction skipped | 30 corrupted |
| Full Eve | 30 blocked, message never sent |
| 15% noise | 30 blocked |

Ciphers: one-time pad (8 key bits per byte, used once) or AES-256-GCM keyed from ≥ 128 QKD bits via SHA-256.
**Key finding:** QKD detects attacks on links but cannot detect a dishonest relay.

## 6. Website and Attack & Defence Arena (M4) · `app/`
Streamlit app with 8 tabs. `qkd/api.py` connects every tab to the members' real code; the sidebar's engine
status shows *real* for all nine functions (`app/demo_engine.py` is only a fallback if a module fails to import).
The Arena runs normal, noisy, Eve and compromised-link scenarios, compares their QBER on one chart, and produces
a rule-based security report (SAFE < 5% ≤ WARNING < 11% ≤ ATTACK; CHSH ≤ 2 → ATTACK; leaked relay → ATTACK)
that can be downloaded.

## 7. Validation
39 automated tests (38 test functions; one is parametrised) check reference values for every protocol
(e.g. QBER 0% / ≈25%, B92 ≈25% kept, E91 |S| ≈ 2.83 and ≤ 2 under attack, fair QRNG passes and biased fails,
exact decryption, failed relay detected). Run `pytest -q`.

## 8. Limitations
* **Simulation only.** Ideal single-photon sources and detectors; no photon loss, dark counts, detector
  efficiency or multi-photon (photon-number-splitting) attacks. Eve performs intercept-resend only.
* **Authenticated classical channel** is assumed, not implemented.
* **Key length** uses the asymptotic 1 − h(Q) bound with a one-standard-error margin, **not a finite-key security
  proof**; the 11% threshold is the asymptotic BB84 bound and is used for B92/E91 only as a common demo rule.
* **QRNG** uses a pseudo-random generator underneath (see §4).
* **Trusted relays** see the key; the network uses shortest-path routing only.
* Randomness is seeded NumPy for reproducibility and is **not cryptographically secure**; this is an educational
  tool, not production cryptography.

## 9. Conclusion
The prototype demonstrates the complete QKD workflow and its security logic: sifting halves the key, measurement
disturbance makes Eve visible as QBER (≈ 25% under full intercept-resend) or as a lost Bell violation, noise and
eavesdropping both raise QBER and cannot be told apart from it alone, error correction and privacy amplification
turn a noisy key into a shared secret, and trusted-node networks extend reach at the cost of trusting every relay.
Future work: photon loss and detector models, finite-key analysis, stronger attacks, and real hardware.
