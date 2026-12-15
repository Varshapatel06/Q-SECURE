# Problem statement: Q-SECURE

**Goal.** Build a reproducible, interactive simulator that shows how quantum key distribution produces a shared secret key,
how noise and eavesdropping appear as QBER, and how the key feeds an end-to-end secure message.

**Why.** Learners can recite "BB84" but rarely see *why* basis mismatch causes sifting, *how* Eve shows up statistically, or
how noise differs from an attack. Q-SECURE makes each step observable.

**Measurable outputs**
1. BB84: no Eve → QBER 0%; full intercept-resend → ≈25%; ≈50% of bits survive sifting.
2. QBER study: QBER vs noise and vs Eve, 30 repeats per point, with the 11% security line; raw CSV + graphs saved.
3. B92 keeps ≈25% of bits (vs ≈50% for BB84). E91: CHSH S ≈ 2.83 without Eve, ≤ 2 with Eve.
4. QRNG passes 4 statistical checks (balance, runs, block, entropy); a biased generator fails.
5. Trusted-node network (Alice→R1→R2→Bob): key reaches Bob; a failed relay is detected/rerouted; Eve on a link gets it rejected.
6. Secure-message demo: hospital report encrypted with the quantum key; Bob reads it exactly; an attack blocks sending.
7. Attack & Defence Arena comparing Normal / Noisy / Eve / Compromised-relay scenarios, plus an automatic text report.

**Scope: included.** Software simulation (Python + NumPy, Qiskit Aer circuits for B92/E91/QRNG and a BB84 cross-check), configurable noise and intercept-resend attack, BB84 post-processing (Cascade error correction, SHA-256 key confirmation, Toeplitz privacy amplification), Streamlit app, tests, docs.

**Scope: not included.** Real quantum hardware or optics; photon loss, detector dark counts, multi-photon pulses; finite-key security proofs;
an implemented authenticated classical channel (it is assumed); other attacks (PNS, blinding); untrusted-relay / quantum-repeater networks; production-grade cryptography.

**Assumptions.** Ideal sources and detectors; noise modelled as random bit flips; Eve uses intercept-resend; QBER limit 11% (asymptotic BB84 bound, used for B92/E91 as a common demo rule); relays are trusted; QRNG bits come from a simulator that uses a pseudo-random generator.
