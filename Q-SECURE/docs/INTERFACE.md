# Interface contract (what the website expects from qkd/)

If your function differs, tell M4 or edit `MAP` / wrap it in `app/adapters.py`. Keyword arguments, dict results.
Bit arrays are numpy 0/1 arrays. QBER threshold = 0.11 (`qkd/common.py: QBER_THRESHOLD`).

| Function (module) | Inputs | Output keys |
|---|---|---|
| `run_bb84` (bb84) | `n_bits, noise=0, eve_prob=0, seed=None` | `n_bits, alice_bits, alice_bases, eve_active, bob_bases, bob_bits, match, sifted_length, sample_size, errors, qber, key_alice, key_bob, key_length, secure` |
| `qber_sweep` (qber) | `kind="noise"\|"eve", n_bits, repeats=30, noise=0, eve_prob=0, seed` | list of rows `{setting, run, qber, sifted}` |
| `run_b92` (b92) | `n_bits, noise, eve_prob, seed` | `n_bits, sifted_length, qber, key_length, secure, ...` |
| `run_e91` (e91) | `n_pairs, noise, eve_prob, seed` | `chsh_S, correlations (3x3: Alice 0,π/4,π/2 × Bob π/4,π/2,3π/4), key_length, qber, entangled` |
| `run_qrng` (qrng) | `n_bits, bias=0.5, seed` | `bits, ones_fraction, tests {name: (value, passed)}, passed, source` |
| `run_network` (network) | `n_bits, noise, failed_relays, eve_links, compromised_relays, use_backup, seed` | `delivered, path, attempts [{path, links [{link, qber, accepted, key_length, sifted_length, errors}], ok, reason}], worst_qber, alice_key, bob_key, key_match, trace, leak_note` |
| `encrypt` / `decrypt` (cipher) | `message, key_bits, mode="XOR"\|"AES"` / `cipher, key_bits, mode` | bytes / str |
| `make_report` (report) | `results` dict (`qber, chsh_S, rng_passed, delivered, failed_relays, eve_links, verdict`) | str |

Link names look like `"Relay 1-Relay 2"`. Relays: Relay 1, 2, 3. Primary path Alice→R1→R2→Bob, backup Alice→R3→Bob.
