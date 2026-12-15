# Q-SECURE: Quantum Key Distribution Lab

Interactive, simulation-based demonstrator of **BB84, B92, E91, QRNG, QBER analysis and trusted-node networks**,
with a secure-message application and an **Attack & Defence Arena**.
**Everything is a simulation (NumPy + Qiskit Aer), not quantum hardware.**

## Run
```bash
pip install -r requirements.txt
streamlit run app/streamlit_app.py        # opens http://localhost:8501
pytest -q                                  # 39 tests (38 functions, one parametrised)
```

## Team and modules
| Member | Module | Files |
|---|---|---|
| M1 | BB84 (+ Cascade error correction, privacy amplification), QBER study, Qiskit cross-check | `qkd/bb84.py`, `qkd/postprocess.py`, `qkd/qber_study.py`, `qkd/crosscheck_qiskit.py`, `qkd/common.py` |
| M2 | B92, E91 (CHSH Bell test), QRNG (+ 4 NIST-style tests), all on Qiskit Aer circuits | `qkd/b92.py`, `qkd/e91.py`, `qkd/qrng.py` |
| M3 | Trusted-node network, secure-message application, rule-based security report | `qkd/network.py`, `qkd/cipher.py`, `qkd/report.py` |
| M4 | Streamlit app, Arena, documentation | `app/`, `docs/` |

`qkd/api.py` connects the app to every member's real code (the app's sidebar "Engine status" shows *real* for
all nine functions). `app/demo_engine.py` is only a safety fallback if a module ever fails to import.

## Reproduce the results
```bash
python -m qkd.qber_study          # M1: QBER vs noise / Eve, key yield (results/, figures/)
python scripts/run_member2.py     # M2: B92 vs BB84, E91 CHSH, QRNG tests
python scripts/m3_experiments.py  # M3: network scenarios, secure-message runs (30 trials each)
```
Docs: `docs/PROBLEM_STATEMENT.md`, `docs/ARCHITECTURE.md`, `docs/USER_GUIDE.md`, `docs/TECHNICAL_REPORT.md`,
per-member reports `docs/report_M1_*.md`, `docs/report_M2_*.md`, `docs/report_M3_*.md`, `docs/VIDEO_SCRIPT.md`.

## Honest limits
Simulation only (ideal sources/detectors, no photon loss, intercept-resend Eve only, authenticated classical
channel assumed). Key lengths use an asymptotic bound, not a finite-key proof. The QRNG runs on a simulator that
uses a pseudo-random generator, so its bits are not certified quantum randomness. Trusted relays see the key.
Educational tool, not production cryptography. Details: `docs/TECHNICAL_REPORT.md` section 8.
