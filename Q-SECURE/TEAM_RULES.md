# Q-SECURE team rules (everyone follows these)

## 1. Files and ownership
| Member | Owns (only they edit these) |
|---|---|
| M1 | `qkd/common.py`, `qkd/bb84.py`, `qkd/qber.py`, `scripts/run_experiments.py`, `tests/test_bb84.py`, `tests/test_qber.py` |
| M2 | `qkd/b92.py`, `qkd/e91.py`, `qkd/qrng.py`, `tests/test_b92.py`, `tests/test_e91.py`, `tests/test_qrng.py` |
| M3 | `qkd/network.py`, `qkd/cipher.py`, `qkd/report.py`, `scripts/m3_experiments.py`, `tests/test_network.py`, `tests/test_cipher.py`, `tests/test_report.py` |
| M4 | `app/` (all), `README.md`, `requirements.txt`, `docs/` (combines everyone's report sections) |

* **Only edit your own files.** Need a change in someone else's file? Message them.
* **Nobody but M1 changes `qkd/common.py`.** Everyone imports from it.

## 2. The shared result format (every protocol function returns this)
```python
{
  "protocol": "BB84",            # BB84 | B92 | E91 | QRNG | NETWORK
  "params": {...},               # every input setting, including the seed
  "n_sent": 500, "sifted_len": 248, "checked": 62, "errors": 7,
  "qber": 0.113,                 # errors / checked
  "key_alice": "0110...", "key_bob": "0111...",
  "secure": False,               # qber < threshold (11% for BB84)
  "steps": [ {...}, ... ],       # first ~20 rows, for the UI table
  "extra": {...},                # protocol-specific (see below)
  "label": "Simulation ... Not quantum hardware."
}
```
Use `make_result(...)` from `qkd/common.py` so the keys are always right.

**`extra` keys other people depend on:**
* E91 (M2): `extra["chsh"]` = the CHSH value S (float). The report and the Arena read it.
* QRNG (M2): `extra["tests"]` = list of `{"name": str, "statistic": float, "p_value": float, "passed": bool}`.
* B92 (M2): `extra["conclusive_ratio"]` (≈ 0.25).
* BB84 (M1): `extra["theory_qber"]`, `extra["sift_ratio"]`, `extra["key_rate"]`, `extra["residual_mismatches"]`.

## 3. Function names (do not rename; the app calls these)
* M1: `run_bb84(n, noise, eve, sample_frac, seed)`, `sweep_noise(...)`, `sweep_eve(...)`, `compare_scenarios(...)`
* M2: `run_b92(n, noise, eve, seed)`, `run_e91(n_pairs, noise, eve, seed)`, `run_qrng(n_bits, bias, seed)`
* M3: `simulate_network(topology, key_len, noise, link_noise, eve_links, disabled, compromised, seed)`,
  `secure_send(message, cipher, noise, eve, seed, reconcile)`, `security_report(result, baseline, scenario)`, `to_markdown(report)`

## 4. Code rules
1. **Every function takes a `seed`** so results can be reproduced (brief: "preserve the code/configuration").
2. **No `print` inside library code.** Return data; the app shows it.
3. **No Streamlit inside `qkd/`.** `qkd/` is pure Python; only `app/` imports Streamlit.
4. **Label everything as a simulation.** Never claim hardware results.
5. **Repeat random experiments** (≥ 30 trials) before stating a conclusion; report mean ± std.
6. **Keep channel noise and Eve separate** in settings, results and explanations.
7. **Write down every assumption** in the module docstring (it goes into the report).

## 5. Testing rules
* Each module has tests that compare results with **known reference values** (e.g. BB84 full Eve → QBER ≈ 25%,
  E91 → |S| ≈ 2.83, B92 → ≈ 25% conclusive).
* **Run `pytest -q` before every push. All tests must pass.** Never push broken code.

## 6. Git rules
1. One shared repo. Work on your own branch: `m1-bb84`, `m2-protocols`, `m3-network`, `m4-app`.
2. `git pull` before you start, push small working steps often.
3. Merge to `main` only when your tests pass. M4 merges into the app.
4. **Never commit `.env`, API keys, `__pycache__/`, `.venv/` or large files.**

## 7. Timeline and sync points
| Time | Must be ready |
|---|---|
| 0:10 | M1 pushes `common.py` |
| 1:00 | M1 pushes `run_bb84` (M3 and M4 depend on it) |
| 1:30 | All protocol modules + tests pushed |
| 2:15 | Everything merged into the app; full run-through together |
| 2:45 | Report sections and docs done |
| 3:00 | Video recorded, submission made |

**If late:** drop extras (download button, relay failure), never a mandatory module. Tell the team early.

## 8. Report rules (each member writes their own section)
Same headings for everyone: **Goal · Simulator & versions · Assumptions · Parameters (n, trials, seeds) ·
Results (table + chart) · Interpretation · Limitations · Conclusion**. Put raw CSVs in `results/`.
