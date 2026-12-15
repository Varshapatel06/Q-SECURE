# Video script (≈ 3 min)

| Time | Screen | Voice-over |
|---|---|---|
| 0:00 | Title + "Simulation, not real quantum hardware" | "Q-SECURE: a lab where you can watch quantum key distribution work, and watch it catch an eavesdropper." |
| 0:15 | BB84 tab, Eve 0 | "Alice sends random bits in random bases. Bob guesses bases too. When they match we keep the bit: about half. QBER is zero." |
| 0:45 | Eve = 1.0 | "Now Eve measures and resends every qubit. Her wrong-basis guesses disturb the key: QBER jumps to about 25%, past the 11% limit. Attack detected." |
| 1:10 | QBER tab | "Thirty runs per point: noise raises QBER about one for one; Eve raises it by up to 25%." |
| 1:30 | B92, E91, QRNG (quick cuts) | "B92 uses two states and keeps 25% of bits. E91 uses entanglement: S near 2.83 is safe, below 2 means attack. The QRNG passes four statistical tests; a biased generator fails." |
| 2:00 | Trusted Nodes | "Keys hop Alice, Relay 1, Relay 2, Bob. Switch a relay off and the key reroutes. Eve on one link: rejected." |
| 2:20 | Secure Message | "A hospital report is encrypted with the quantum key; Bob reads it exactly. With an attack, the message is blocked." |
| 2:40 | Arena | "The Arena compares Normal, Noisy, Eve and Compromised relay, and writes a security report." |
| 2:55 | Limitations slide | "This is a simulation: ideal detectors, trusted relays. Thank you." |
