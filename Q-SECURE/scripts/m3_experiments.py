"""M3: generate raw data for the report: network scenarios repeated over many seeds, plus message runs.
Run from the project root:  python scripts/m3_experiments.py"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from qkd.cipher import SCENARIOS, secure_send   # noqa: E402
from qkd.network import simulate_network         # noqa: E402

TRIALS = 30
SCEN = {
    "chain_normal": dict(topology="chain"),
    "chain_relay_failed": dict(topology="chain", disabled={"R1"}),
    "mesh_relay_failed": dict(topology="mesh", disabled={"R1"}),
    "mesh_eve_on_R1-R2": dict(topology="mesh", eve_links={"R1-R2"}),
    "chain_eve_on_R2-Bob": dict(topology="chain", eve_links={"R2-Bob"}),
    "chain_compromised_R2": dict(topology="chain", compromised={"R2"}),
    "chain_noise_6pct": dict(topology="chain", noise=0.06),
}
os.makedirs("results", exist_ok=True)
with open("results/network_runs.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["scenario", "trial", "status", "path", "delivered", "leaked_to", "link", "link_qber", "link_status"])
    summary = {}
    for name, kw in SCEN.items():
        for t in range(TRIALS):
            r = simulate_network(seed=1000 + t, **kw)
            summary.setdefault(name, {}).setdefault(r["status"], 0)
            summary[name][r["status"]] += 1
            for ln in r["links"]:
                w.writerow([name, t, r["status"], "-".join(r["path"] or []), r["delivered"], "|".join(r["leaked_to"]),
                            ln["link"], "" if ln["qber"] is None else round(ln["qber"], 4), ln["status"]])
with open("results/network_summary.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["scenario", "trials", "delivered", "delivered_but_leaked", "failed"])
    for name, c in summary.items():
        w.writerow([name, TRIALS, c.get("delivered", 0), c.get("delivered_but_leaked", 0), c.get("failed", 0)])
with open("results/message_runs.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["scenario", "noise", "eve", "reconcile", "trial", "qber", "status", "match"])
    for noise, eve, rec in [(0, 0, True), (0.05, 0, True), (0.05, 0, False), (0, 1.0, True), (0.15, 0, True)]:
        for t in range(TRIALS):
            o = secure_send(SCENARIOS["hospital"][2], noise=noise, eve=eve, reconcile=rec, seed=2000 + t)
            w.writerow(["hospital", noise, eve, rec, t, round(o["qkd"]["qber"], 4), o["status"], o["match"]])
print(open("results/network_summary.csv").read())
