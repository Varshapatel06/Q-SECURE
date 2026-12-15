# Release notes

## v1.1 (final)
- All tabs run the team's real code through `qkd/api.py` (M1 BB84/QBER, M2 B92/E91/QRNG, M3 network/message/report);
  the demo engine is only a fallback. Sidebar engine status shows *real* for all nine functions.
- BB84 pipeline includes Cascade error correction, SHA-256 key confirmation and Toeplitz privacy amplification
  (used by the BB84 tab, the network links and the secure-message app).
- Network and message app reuse M1's BB84; failed confirmation starts a new session.
- New visual design: animated hero (photons Alice → Eve? → Bob), dark quantum theme, SAFE/ATTACK badges.
- Full technical report (`docs/TECHNICAL_REPORT.md`) with results from all members.
- 39 automated tests (38 test functions, one parametrised).
- Known limitations: simulation only; ideal source and detectors; intercept-resend Eve only; no finite-key proof;
  QRNG uses a pseudo-random generator underneath; trusted relays see the key. See the report, section 8.

## v1.0
- Streamlit app with 8 tabs, adapter layer with demo fallback, Arena with downloadable report, initial docs.
