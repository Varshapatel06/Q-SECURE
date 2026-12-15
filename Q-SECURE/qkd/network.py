"""Trusted-node QKD network. Owner: M3.

Model (stated assumptions):
  * Each physical link runs its own BB84 session and produces a link key (QKD only works point to point).
  * End-to-end key forwarding, hop by hop: Alice picks a session key K and sends K XOR k1 to relay R1; R1
    decrypts with k1 and re-encrypts with k2, and so on, until Bob decrypts K.
  * TRUST ASSUMPTION: every relay sees K in plain form. QKD cannot detect a dishonest relay; that is the
    main weakness of trusted-node networks. A compromised relay therefore leaks K silently.
  * A link whose QBER is at or above the threshold (noise or Eve) is aborted and not used for routing.
  * A disabled (failed) relay removes all of its links. If no path is left, forwarding fails.
  * Each link uses M1's BB84 pipeline (QBER check, Cascade error correction, privacy amplification).
"""
from __future__ import annotations

from collections import deque
from typing import Optional

from qkd.bb84 import run_bb84
from qkd.common import LABEL, QBER_THRESHOLD, bits_to_str, bytes_to_bits, rng


def link_bb84(n: int, noise: float, eve: float, seed: Optional[int]) -> dict:
    """One BB84 session on one link (M1's implementation), as a plain dict."""
    r = run_bb84(n=n, noise=noise, eve_fraction=eve, seed=seed)
    return {"qber": r.qber if r.qber is not None else 1.0, "status": r.status, "secure": r.status == "SAFE",
            "sifted_len": r.sifted_length, "checked": r.sample_size,
            "errors": int(round((r.qber or 0) * r.sample_size)),
            "key_alice": bytes_to_bits(r.final_key), "key_bob": bytes_to_bits(r.bob_key),
            "leaked_bits": r.leaked_bits}

TOPOLOGIES = {
    # chain: the minimum required demonstration
    "chain": {"nodes": ["Alice", "R1", "R2", "Bob"],
              "links": [("Alice", "R1"), ("R1", "R2"), ("R2", "Bob")]},
    # mesh: a backup route through R3, so failures and attacks can be routed around
    "mesh": {"nodes": ["Alice", "R1", "R2", "R3", "Bob"],
             "links": [("Alice", "R1"), ("R1", "R2"), ("R2", "Bob"), ("Alice", "R3"), ("R3", "Bob")]},
}


def _link_name(u: str, v: str) -> str:
    return f"{u}-{v}"


def _find_path(nodes: list[str], usable: list[tuple[str, str]], src: str = "Alice", dst: str = "Bob") -> Optional[list[str]]:
    adj = {n: [] for n in nodes}
    for u, v in usable:
        adj[u].append(v)
        adj[v].append(u)
    prev, q = {src: None}, deque([src])
    while q:
        x = q.popleft()
        if x == dst:
            path = []
            while x is not None:
                path.append(x)
                x = prev[x]
            return path[::-1]
        for y in adj.get(x, []):
            if y not in prev:
                prev[y] = x
                q.append(y)
    return None


def _xor(a: str, b: str) -> str:
    return "".join("1" if x != y else "0" for x, y in zip(a, b))


def simulate_network(topology: str = "chain", key_len: int = 128, noise: float = 0.02,
                     link_noise: Optional[dict] = None, eve_links: Optional[set] = None,
                     disabled: Optional[set] = None, compromised: Optional[set] = None,
                     seed: Optional[int] = None) -> dict:
    """Run BB84 on every link, route around bad links/nodes, forward a session key Alice -> Bob."""
    topo = TOPOLOGIES[topology]
    nodes, links = topo["nodes"], topo["links"]
    link_noise, eve_links = link_noise or {}, set(eve_links or ())
    disabled, compromised = set(disabled or ()), set(compromised or ())
    r = rng(seed)
    n_per_link = max(6000, key_len * 40)        # long enough that error correction + confirmation rarely fails

    link_rows, link_keys, usable = [], {}, []
    for k, (u, v) in enumerate(links):
        name = _link_name(u, v)
        row = {"link": name, "noise": link_noise.get(name, noise), "eve": name in eve_links,
               "qber": None, "key_bits": 0, "sifted_len": 0, "checked": 0, "errors": 0, "status": ""}
        if u in disabled or v in disabled:
            row["status"] = f"down ({u if u in disabled else v} failed)"
            link_rows.append(row)
            continue
        res = link_bb84(n_per_link, row["noise"], 1.0 if row["eve"] else 0.0,
                        None if seed is None else seed * 100 + k)
        row.update(qber=res["qber"], key_bits=len(res["key_alice"]), sifted_len=res["sifted_len"],
                   checked=res["checked"], errors=res["errors"])
        if res["status"] == "ABORT_QBER":
            row["status"] = f"aborted (QBER {res['qber']:.1%} > {QBER_THRESHOLD:.0%})"
        elif res["status"] == "ABORT_MISMATCH":
            row["status"] = "aborted (error-correction confirmation failed: key discarded)"
        elif not res["secure"]:
            row["status"] = f"aborted ({res['status']}: no secret key left after error correction)"
        elif len(res["key_alice"]) < key_len:
            row["status"] = f"aborted (only {len(res['key_alice'])} key bits)"
        else:
            row["status"] = "ok"
            link_keys[(u, v)] = link_keys[(v, u)] = res["key_alice"][:key_len]   # idealised error correction
            usable.append((u, v))
        link_rows.append(row)

    live_nodes = [n for n in nodes if n not in disabled]
    path = _find_path(live_nodes, usable) if "Alice" in live_nodes and "Bob" in live_nodes else None
    session_key = bits_to_str(r.integers(0, 2, key_len))
    hops, leaked_to, delivered, bob_key = [], [], False, None
    if path:
        carried = _xor(session_key, link_keys[(path[0], path[1])])      # Alice encrypts with k1
        hops.append({"hop": f"{path[0]} → {path[1]}", "sent": carried[:24] + "…",
                     "action": f"Alice encrypts K with link key {path[0]}-{path[1]}"})
        for i in range(1, len(path) - 1):
            node, nxt = path[i], path[i + 1]
            plain = _xor(carried, link_keys[(path[i - 1], node)])         # relay decrypts: sees K
            if node in compromised:
                leaked_to.append(node)
            carried = _xor(plain, link_keys[(node, nxt)])                 # re-encrypts for the next hop
            hops.append({"hop": f"{node} → {nxt}", "sent": carried[:24] + "…",
                         "action": f"{node} decrypts (sees K{' and LEAKS it' if node in compromised else ''}) "
                                   f"and re-encrypts with link key {node}-{nxt}"})
        bob_key = _xor(carried, link_keys[(path[-2], path[-1])])
        delivered = bob_key == session_key

    if not path:
        status = "failed"
        reason = ("No working route from Alice to Bob: " +
                  ", ".join(f"{x['link']} {x['status']}" for x in link_rows if x["status"] != "ok"))
    elif leaked_to:
        status = "delivered_but_leaked"
        reason = (f"Key reached Bob via {' → '.join(path)}, but compromised relay(s) {', '.join(leaked_to)} saw it. "
                  "QKD cannot detect this: trusted relays must really be trusted.")
    else:
        status = "delivered"
        reason = f"Key delivered via {' → '.join(path)}; every relay on the path is assumed trusted."
    return {
        "protocol": "NETWORK", "label": LABEL,
        "params": {"topology": topology, "key_len": key_len, "noise": noise, "link_noise": link_noise,
                   "eve_links": sorted(eve_links), "disabled": sorted(disabled), "compromised": sorted(compromised),
                   "seed": seed, "qubits_per_link": n_per_link},
        "nodes": nodes, "links": link_rows, "path": path, "hops": hops,
        "session_key": session_key, "bob_key": bob_key, "delivered": delivered,
        "leaked_to": leaked_to, "status": status, "reason": reason,
        "secure": status == "delivered",
        "trusted_nodes": [n for n in (path or [])[1:-1]],
    }
