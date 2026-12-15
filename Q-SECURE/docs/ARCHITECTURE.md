# Architecture and protocol flow

```mermaid
flowchart LR
  A[Alice: random bits + bases] --> C{Quantum channel<br/>noise + optional Eve}
  C --> B[Bob: random bases, measures]
  B --> S[Basis comparison / sifting]
  S --> Q[QBER on a sample]
  Q -->|QBER ≤ 11%| EC[Cascade error correction + confirmation]
  EC --> PA[Privacy amplification]
  PA --> K[Shared secret key]
  Q -->|QBER > 11%| X[Attack detected: discard key]
  K --> M[Encrypt message XOR/AES -> Bob decrypts]
```

Plain text: Alice's preparation → channel / possible Eve → Bob's measurement → basis comparison → sifting → QBER / security check → shared-key use.

## Software layers
```
app/tabs/*  (8 tabs)  ->  app/adapters.py  ->  qkd/api.py  ->  qkd/bb84.py, b92.py, e91.py, qrng.py, network.py, cipher.py, report.py
                                         \->  app/demo_engine.py (fallback only if a module fails to import)
```
`adapters.call(name, **kwargs)` calls `qkd.api.<name>` (which converts each member's output to the app's format),
falls back to the demo engine only on failure, and returns `(result, "real"|"demo", warning)`.
Each tab shows which engine produced its numbers. Interface: `docs/INTERFACE.md`.

## Trusted-node key forwarding
Alice → R1 → R2 → Bob. Each link runs BB84 → link keys K1, K2, K3. Alice's key K: sends K⊕K1 → R1 unlocks (K), re-locks K⊕K2 → R2 unlocks, re-locks K⊕K3 → Bob unlocks K.
Every relay sees K (trusted-node assumption). A link with QBER > 11% is rejected; a dead relay forces the backup route Alice → R3 → Bob.
