"""Automatic security report (rule-based, no ML). Owner: M3.

Reads any result dict from the shared format (BB84, B92, E91, QRNG, NETWORK) and writes findings and
recommendations. Thresholds:
  QBER  < 5%  -> SAFE      (normal channel)
  QBER 5-11%  -> WARNING   (noisy: key shrinks, investigate)
  QBER >= 11% -> ATTACK    (no secure key possible; discard)
  E91 |S| > 2 -> entanglement verified; |S| <= 2 -> ATTACK (Bell inequality not violated)
"""
from __future__ import annotations

import json
from datetime import datetime
from typing import Optional

from qkd.common import QBER_THRESHOLD, key_rate

WARN = 0.05


def as_dict(res) -> dict:
    """Accept M1's Result object (BB84) or any team member's dict, and return one common dict."""
    if hasattr(res, "row"):                                   # M1 Result dataclass
        return {"protocol": res.protocol, "qber": res.qber if res.qber is not None else 0.0,
                "checked": res.sample_size, "sifted_len": res.sifted_length, "n_sent": res.n_sent,
                "status": res.status, "chsh": res.chsh_s, "label": "Simulation, not quantum hardware.",
                "params": {"noise": res.noise, "eve": res.eve_fraction, "seed": res.seed}}
    d = dict(res)
    d.setdefault("checked", d.get("sample_size"))
    d.setdefault("sifted_len", d.get("sifted_length"))
    d.setdefault("n_sent", d.get("n_bits", d.get("n_pairs")))
    if "params" not in d:
        d["params"] = {"noise": d.get("noise", 0), "eve": d.get("eve_fraction", d.get("eve_prob", 0)), "seed": d.get("seed")}
    return d


def _qber_findings(res: dict, baseline: Optional[dict]) -> tuple[str, list, list]:
    q, p = res["qber"], res.get("params", {})
    f, rec = [], []
    f.append(f"Observed QBER {q:.1%} on {res.get('checked', '?')} checked bits "
             f"({res.get('sifted_len', '?')} sifted of {res.get('n_sent', '?')} sent).")
    if res.get("checked", 0) and res["checked"] < 50:
        f.append(f"Only {res['checked']} bits were checked, so the QBER estimate is rough; send more qubits.")
        rec.append("Increase the number of qubits so the QBER estimate is statistically reliable.")
    if q >= QBER_THRESHOLD:
        verdict = "ATTACK"
        f.append(f"QBER is at or above the {QBER_THRESHOLD:.0%} security threshold: no secret key can be extracted.")
        if 0.18 <= q <= 0.32:
            f.append("A QBER near 25% is the signature of a full intercept-resend attack (Eve guesses the wrong "
                     "basis half the time, causing 50% errors on those qubits).")
        rec += ["Discard this key and do not encrypt anything with it.",
                "Check the channel for eavesdropping; retry on another link or later."]
    elif q >= WARN:
        verdict = "WARNING"
        f.append(f"QBER is below {QBER_THRESHOLD:.0%} but above {WARN:.0%}: the key is usable after error correction and "
                 f"privacy amplification, but only about {key_rate(q):.0%} of it stays secret.")
        rec += ["Investigate the source of errors (noise or partial eavesdropping); QBER alone cannot tell them apart.",
                "Apply error correction and privacy amplification before using the key."]
    else:
        verdict = "SAFE"
        f.append(f"QBER is below {WARN:.0%}: consistent with a normal channel; about {key_rate(q):.0%} of the sifted key "
                 "remains secret after privacy amplification.")
        rec.append("Key can be used after standard error correction and privacy amplification.")
    if p.get("eve"):
        f.append(f"Scenario setting: Eve intercepted {p['eve']:.0%} of qubits.")
    if p.get("noise"):
        f.append(f"Scenario setting: channel noise {p['noise']:.0%} (bit-flip).")
    if baseline is not None:
        d = q - baseline["qber"]
        f.append(f"Compared with the normal-channel baseline ({baseline['qber']:.1%}), QBER changed by {d:+.1%}.")
    return verdict, f, rec


def security_report(res, baseline=None, scenario: str = "") -> dict:
    res = as_dict(res)
    baseline = as_dict(baseline) if baseline is not None else None
    proto = res.get("protocol", "?")
    f, rec = [], []
    if proto in ("BB84", "B92"):
        verdict, f, rec = _qber_findings(res, baseline)
        if proto == "B92":
            f.append("B92 keeps fewer bits than BB84 (only conclusive results, ~25%) and is more sensitive to loss.")
    elif proto == "E91":
        s = abs(res.get("chsh_s") or res.get("chsh") or res.get("extra", {}).get("chsh", 0.0) or 0.0)
        if s > 2:
            verdict = "SAFE" if res.get("qber", 0) < WARN else "WARNING"
            f.append(f"CHSH |S| = {s:.3f} > 2: the Bell inequality is violated, so the pairs are entangled and no "
                     "local hidden variable (or intercept-resend Eve) explains the correlations.")
            rec.append("Entanglement verified; use the matching-basis results as the key.")
        else:
            verdict = "ATTACK"
            f.append(f"CHSH |S| = {s:.3f} <= 2: no Bell violation. Entanglement is broken, consistent with an eavesdropper "
                     "measuring the particles.")
            rec.append("Discard the key: the source or channel is not trustworthy.")
        f.append(f"Key QBER {res.get('qber', 0):.1%}.")
    elif proto == "QRNG":
        tests = res.get("extra", {}).get("tests", [])
        if isinstance(res.get("tests"), dict):                  # M2 QRNG format {name: {p_value, passed}}
            tests = [{"name": k, **v} for k, v in res["tests"].items()]
        failed = [t["name"] for t in tests if not t.get("passed")]
        verdict = "SAFE" if not failed else "WARNING"
        f.append(f"{len(tests) - len(failed)}/{len(tests)} statistical tests passed.")
        if failed:
            f.append("Failed: " + ", ".join(failed) + ". The bits are biased or patterned.")
            rec.append("Do not use these bits as key material; check the generator.")
        else:
            rec.append("Bits show no detectable bias in these basic tests (this does not prove true randomness).")
    elif proto == "NETWORK":
        st = res["status"]
        verdict = {"delivered": "SAFE", "delivered_but_leaked": "ATTACK", "failed": "WARNING"}[st]
        f.append(res["reason"])
        for ln in res["links"]:
            if ln["status"] != "ok":
                f.append(f"Link {ln['link']}: {ln['status']}.")
        if res.get("path"):
            f.append(f"Trusted relays on the route: {', '.join(res['trusted_nodes']) or 'none'}.")
        if st == "delivered_but_leaked":
            rec += ["Treat the session key as compromised and replace the leaking relay.",
                    "Reduce trust exposure: shorter routes, or entanglement-based relays in future networks."]
        elif st == "failed":
            rec += ["Restore the failed relay or add a backup route.", "Retry once the aborted links are fixed."]
        else:
            rec.append("Key can be used; physical security of every relay remains a requirement.")
    else:
        verdict, f = "UNKNOWN", [f"No rules for protocol {proto}."]
    return {"protocol": proto, "scenario": scenario, "verdict": verdict, "findings": f, "recommendations": rec,
            "params": res.get("params", {}), "label": res.get("label", ""),
            "generated": datetime.now().strftime("%Y-%m-%d %H:%M")}


def to_markdown(rep: dict, metrics: Optional[dict] = None) -> str:
    icon = {"SAFE": "✅", "WARNING": "⚠️", "ATTACK": "🚨"}.get(rep["verdict"], "•")
    lines = [f"# Security report: {rep['protocol']}" + (f" ({rep['scenario']})" if rep["scenario"] else ""),
             f"_Generated {rep['generated']} · {rep['label']}_", "", f"## Verdict: {icon} {rep['verdict']}", "",
             "## Findings", *[f"- {x}" for x in rep["findings"]], "", "## Recommendations",
             *[f"- {x}" for x in rep["recommendations"]], "", "## Parameters", "```json",
             json.dumps(rep["params"], indent=1, default=str), "```"]
    if metrics:
        lines += ["", "## Metrics", *[f"- **{k}**: {v}" for k, v in metrics.items()]]
    return "\n".join(lines) + "\n"
