# User, facilitator and demo guide

**Prerequisites:** Python 3.10+, `pip install -r requirements.txt`, then `streamlit run app/streamlit_app.py` (opens in the browser).
Every page is labelled *Simulation, not real quantum hardware*. Tip: keep the sidebar seed fixed to get repeatable numbers.

| Tab | Do this | Expected | Ask the learners |
|---|---|---|---|
| BB84 | 200 qubits, Eve 0, Run | QBER 0%, ~50% sifted | Why do half the bits get discarded? |
| BB84 | Eve = 1.0, Run | QBER ≈ 25%, red ATTACK | Why 25% and not 50%? (Eve guesses the right basis half the time; wrong guesses err half the time.) |
| QBER | Sweep noise, then sweep Eve | Noise line ≈ y=x; Eve line ≈ 0.25·x | Can QBER alone tell noise from Eve? |
| B92 | Run with defaults | B92 keeps ≈25%, BB84 ≈50% | What does B92 save and what does it cost? |
| E91 | Eve 0, then Eve 1 | S ≈ 2.8 → S ≈ 1.4 | What does S > 2 prove? |
| QRNG | Run | Fair passes 4/4, biased fails | Which test catches bias first? |
| Trusted Nodes | Switch Relay 2 off (backup on/off); Eve on Relay 1-Relay 2 | Reroute / fail; link rejected | Why must relays be trusted? |
| Secure Message | Send clean; then Eve on | Bob reads exact text; "Attack detected, message NOT sent" | Where does the key come from? |
| Arena | Run all scenarios | Normal, Noisy SAFE; Eve, Compromised relay ATTACK; download report | Which scenario is hardest to judge from QBER alone? |

**Facilitator flow (10 min):** BB84 clean → add Eve → QBER sweep → Arena "Run all" → Secure Message blocked by an attack. Close with limitations (ideal detectors, trusted relays).
**Troubleshooting:** blank graphs → press the Run button; sidebar "Engine status" shows demo vs real code.
