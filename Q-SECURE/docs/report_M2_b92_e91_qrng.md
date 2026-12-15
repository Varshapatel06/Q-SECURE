# B92, E91 and QRNG (Member 2)

All results are from the Qiskit Aer simulator, not real quantum hardware. Each point is
the mean of 30 seeded runs. Raw data: `results/b92_raw.csv`, `e91_raw.csv`, `qrng_tests.csv`.

## 2. B92

**Method.** Alice sends |0> for bit 0 and |+> for bit 1. Bob measures in the Z or X basis
at random. Z result 1 means bit 1; X result |-> means bit 0; everything else is dropped.
Half of the sifted bits are revealed to estimate the QBER and then discarded.
2000 qubits per run. Eve does intercept-resend in a random Z or X basis. Noise flips
Bob's measured result with probability p.

**Theory.** With Eve intercepting a fraction f: bits kept = 0.25 + 0.125f, QBER = f/(2+f).
With noise p and no Eve: QBER = 2p/(1+2p).

| Eve fraction | Bits kept | QBER |
|---|---|---|
| 0 | 24.9% | 0.0% |
| 0.5 | 31.3% | 20.2% |
| 1.0 | 37.6% | 33.8% |

**Comparison with BB84 (theoretical BB84 values).**

| | BB84 | B92 |
|---|---|---|
| States sent | 4 | 2 |
| Bits kept, ideal | 50% | 25% |
| QBER, full intercept-resend | 25% | 33.3% |
| QBER from noise p (bit flip) | p | 2p/(1+2p) |

B92 is simpler to prepare but keeps half as many bits and turns the same noise into a
higher QBER: it passes 11% at p of about 6%. A rise in the fraction of kept bits above
25% is a second warning sign.

**Limitations.** The 11% limit is derived for BB84 and is used here only as a common demo
rule; it is not a B92 security proof. A stronger Eve can use unambiguous state
discrimination and hide behind channel loss. Loss is not modelled.

## 3. E91

**Method.** Pairs are prepared in (|00>+|11>)/sqrt(2). Alice picks 0, 45 or 90 degrees,
Bob picks 45, 90 or 135 degrees (Bloch sphere angles). Equal angles give key bits (2/9 of
pairs). The settings (0,45), (0,135), (90,45), (90,135) give
S = E(0,45) - E(0,135) + E(90,45) + E(90,135). Other pairs are dropped. 4000 pairs per
run. The pair is accepted only if S > 2 and QBER <= 11%. Eve measures Bob's qubit at a
random angle from {0, 45, 90, 135} and resends it.

**Theory.** S = 2*sqrt(2) - f*sqrt(2), QBER = f/4. With noise p: S = 2*sqrt(2)*(1-2p), QBER = p.

| Eve fraction | S | QBER | Runs accepted |
|---|---|---|---|
| 0 | 2.83 | 0.0% | 100% |
| 0.2 | 2.55 | 4.8% | 100% |
| 0.4 | 2.28 | 10.0% | 80% |
| 0.6 | 1.96 | 14.7% | 0% |
| 1.0 | 1.42 | 24.8% | 0% |

**Interpretation.** Full interception destroys the entanglement and S falls to about 1.41.
Partial interception does **not** always push S to 2 or below: S stays above 2 until Eve
intercepts about 59% of pairs. The QBER limit rejects the key earlier, at about 44%.
Weaker attacks look like channel noise and are accepted. A real system must remove
Eve's partial knowledge with error correction and privacy amplification, which this
project does not implement. S and QBER also cannot say whether errors came from noise
or from Eve.

**Limitations.** Ideal source and detectors, no loss, one particular Eve strategy.

## 4. QRNG

**Method.** One qubit, H gate, measure, repeated 10,000 times. The biased source replaces
H with an RY rotation giving P(1) = 0.7. Tests follow NIST SP 800-22 (pass if p >= 0.01).

| Test (passes out of 30) | Fair | Biased |
|---|---|---|
| Frequency (0/1 balance) | 29 | 0 |
| Block frequency (128-bit blocks) | 30 | 0 |
| Runs | 30 | 0 |
| Approximate entropy (m = 2) | 30 | 0 |
| Mean fraction of ones | 0.499 | 0.701 |
| Mean Shannon entropy per bit | 0.9999 | 0.880 |

The one failure of the fair source is expected: at a 0.01 level, about 1 in 100 tests
fails by chance.

**Limitations.** The simulator uses a pseudo-random generator, so these bits are not true
quantum randomness and must not be used as real cryptographic keys. Passing four tests
does not prove randomness.
