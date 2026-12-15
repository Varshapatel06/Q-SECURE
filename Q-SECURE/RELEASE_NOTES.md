
## v1.2
- Arena: "Compromised relay" now really simulates a dishonest relay (`compromised_relays`): QBER stays normal (~1%) but the key leaks, shown as LEAKED (undetected). The old link-tap case is kept as a separate "Eve on relay link" scenario (QBER ~25%, rejected).
- Engine status now executes each function once (runtime check) instead of only checking the import; any fallback to the demo engine is shown.
- requirements.txt pinned to the tested versions.
- Interactive step-by-step walkthrough in every tab.
