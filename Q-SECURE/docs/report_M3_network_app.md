# 5. Trusted-node networks and the secure-message application (M3)

## 5.1 Goal
Show how a QKD key, which only works point to point, can be extended over several hops with trusted relays, and
how the resulting key protects a real message with a classical symmetric cipher. Measurable outputs: delivery
success, per-link QBER, the relays that must be trusted, and whether Bob decrypts the exact message.

## 5.2 Simulator
Python 3.12, NumPy, M1's BB84 pipeline (`qkd/bb84.py`: QBER check, Cascade error correction, confirmation hash, Toeplitz privacy amplification), `cryptography` (AES-256-GCM).
**Everything here is a simulation, not a hardware experiment.**

## 5.3 Assumptions
* Each link runs an independent BB84 session; a link is aborted if its estimated QBER is ≥ 11%.
* Relays forward the end-to-end key hop by hop (decrypt with the incoming link key, re-encrypt with the outgoing one),
  so **every relay sees the key**. This is the trust assumption of trusted-node networks; QKD cannot detect a
  dishonest relay.
* Each link and each message key uses M1's full post-processing: Cascade error correction, a 64-bit confirmation
  check (a failed check discards the key and a new session is run), and privacy amplification.
* The classical channel is authenticated. Eve on a link performs a full intercept-resend attack.
* One-time pad: 8 key bits per message byte, each key bit used once. AES: key = SHA-256 of ≥ 128 QKD bits.

## 5.4 Parameters
Key length 128 bits per network session; 6000 qubits per link; QBER sample 25% of the sifted bits; default link
noise 2%. Every scenario repeated **30 times** (seeds 1000–1029 for the network, 2000–2029 for messages).
Raw data: `results/network_runs.csv`, `results/network_summary.csv`, `results/message_runs.csv`
(regenerate with `python scripts/m3_experiments.py`).

## 5.5 Results

**Network scenarios (30 trials each)**

| Scenario | Delivered | Delivered but leaked | Failed |
|---|---|---|---|
| Chain Alice–R1–R2–Bob, normal | 30 | 0 | 0 |
| Chain, relay R1 failed | 0 | 0 | 30 |
| Mesh (backup via R3), R1 failed | 30 (rerouted via R3) | 0 | 0 |
| Mesh, Eve on link R1–R2 | 30 (link aborted, rerouted) | 0 | 0 |
| Chain, Eve on link R2–Bob | 0 | 0 | 30 |
| Chain, compromised relay R2 | 0 | **30** | 0 |
| Chain, 6% noise on every link | 30 | 0 | 0 |

**Secure-message application (hospital report, one-time pad, 30 trials each)**

| Channel | Error correction | Result |
|---|---|---|
| Clean | yes | 30/30 delivered, decrypted exactly |
| 5% noise | yes | 30/30 delivered |
| 5% noise | **no** | 30/30 **corrupted** (residual key errors garble the message) |
| Full Eve | yes | 30/30 **aborted**, message not sent |
| 15% noise | yes | 30/30 aborted (QBER above 11%) |

## 5.6 Interpretation
* Trusted relays extend QKD beyond one link, but the end-to-end key is only as safe as the **least trustworthy
  relay**: a compromised relay leaks the key in every trial while every link's QBER looks normal.
* An eavesdropper on a link is caught by that link's QBER (≈ 25–30%); with a backup route the network routes around
  the attacked link, without one the key cannot be delivered.
* With 6% noise on every link all 30 sessions still succeed, because error correction and privacy amplification
  absorb the errors; the cost is a shorter key per link.
* Error correction is essential: even a 5% QBER that passes the security check leaves residual errors that garble
  the one-time-pad decryption.

## 5.7 Limitations
* QBER is estimated from a finite sample; with short sessions the estimate fluctuates (M1 studies this in
  `results/detection_vs_sample.csv`). Real systems use finite-key analysis.
* No photon loss or detector effects; Eve only performs intercept-resend.
* Routing uses shortest path only; no key-rate or cost metrics.

## 5.8 Conclusion
The prototype shows the complete workflow (QKD key → security check → error correction → symmetric encryption →
decryption) and the key property of trusted-node networks: QKD detects attacks on links, but not dishonest relays.
