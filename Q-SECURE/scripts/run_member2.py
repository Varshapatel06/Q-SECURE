"""Regenerates all Member 2 files in results/.  Run from the project root:
    python scripts/run_member2.py
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from qkd.b92 import run_b92          # noqa: E402
from qkd.e91 import run_e91          # noqa: E402
from qkd.qrng import run_qrng        # noqa: E402

OUT = ROOT / "results"
REPEATS = 30
LEVELS = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
NOISE = [0, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12, 0.15, 0.18]
SIM = "Simulation, not real quantum hardware"


def sweep(func, size):
    rows = []
    for kind, values in (("eve", LEVELS), ("noise", NOISE)):
        for i, level in enumerate(values):
            for rep in range(REPEATS):
                seed = (100000 if kind == "noise" else 0) + 1000 * i + rep
                kwargs = {"noise": level} if kind == "noise" else {"eve_fraction": level}
                r = func(size, seed=seed, **kwargs)
                rows.append({"sweep": kind, "level": level, "repeat": rep, "seed": seed,
                             "size": size, "sifted_length": r["sifted_length"],
                             "sifted_fraction": r["sifted_fraction"],
                             "sample_size": r["sample_size"],
                             "errors_in_sample": r["errors_in_sample"],
                             "qber": r["qber"], "chsh_s": r.get("chsh_s"),
                             "secure": r["secure"]})
    return pd.DataFrame(rows)


def main():
    OUT.mkdir(exist_ok=True)

    b92 = sweep(run_b92, 2000)
    b92.to_csv(OUT / "b92_raw.csv", index=False)
    eve = b92[b92.sweep == "eve"].groupby("level")[["qber", "sifted_fraction"]].agg(["mean", "std"])

    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    ax[0].errorbar(eve.index, eve.qber["mean"] * 100, eve.qber["std"] * 100,
                   marker="o", label="B92 (simulated)")
    ax[0].plot(LEVELS, [25 * f for f in LEVELS], "--", label="BB84 (theory)")
    ax[0].axhline(11, color="red", ls=":", label="11% limit")
    ax[0].set(xlabel="Fraction intercepted by Eve", ylabel="QBER (%)", title="Errors caused by Eve")
    ax[1].errorbar(eve.index, eve.sifted_fraction["mean"] * 100,
                   eve.sifted_fraction["std"] * 100, marker="o", label="B92 (simulated)")
    ax[1].plot(LEVELS, [50] * len(LEVELS), "--", label="BB84 (theory)")
    ax[1].set(xlabel="Fraction intercepted by Eve", ylabel="Bits kept (%)",
              ylim=(0, 60), title="Sifting efficiency")
    for x in ax:
        x.legend()
        x.grid(alpha=0.3)
    fig.suptitle(f"B92 vs BB84, mean ± std of {REPEATS} runs. {SIM}")
    fig.tight_layout()
    fig.savefig(OUT / "b92_vs_bb84.png", dpi=150)

    e91 = sweep(run_e91, 4000)
    e91.to_csv(OUT / "e91_raw.csv", index=False)

    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    for x, kind, label in ((ax[0], "eve", "Fraction intercepted by Eve"),
                           (ax[1], "noise", "Bit-flip noise probability")):
        g = e91[e91.sweep == kind].groupby("level").chsh_s.agg(["mean", "std"])
        x.errorbar(g.index, g["mean"], g["std"], marker="o", label="Measured S")
        x.axhline(2 * 2**0.5, color="green", ls="--", label="Quantum maximum 2.83")
        x.axhline(2, color="red", ls=":", label="Classical limit 2")
        x.set(xlabel=label, ylim=(1, 3.1))
        x.legend()
        x.grid(alpha=0.3)
    ax[0].set_ylabel("CHSH value S")
    fig.suptitle(f"E91 Bell test, mean ± std of {REPEATS} runs. {SIM}")
    fig.tight_layout()
    fig.savefig(OUT / "e91_chsh.png", dpi=150)

    rows = []
    for name, p_one in (("fair", 0.5), ("biased", 0.7)):
        for rep in range(REPEATS):
            seed = 5000 + rep + (100 if name == "biased" else 0)
            r = run_qrng(10000, p_one=p_one, seed=seed)
            row = {"generator": name, "p_one": p_one, "repeat": rep, "seed": seed,
                   "n_bits": r["n_bits"], "fraction_of_ones": r["fraction_of_ones"],
                   "shannon_entropy": r["shannon_entropy"]}
            for test, t in r["tests"].items():
                row[f"{test}_p"] = t["p_value"]
                row[f"{test}_pass"] = t["passed"]
            row["all_passed"] = r["all_passed"]
            rows.append(row)
    qrng = pd.DataFrame(rows)
    qrng.to_csv(OUT / "qrng_tests.csv", index=False)

    print("\nB92 means\n", b92.groupby(["sweep", "level"])[["sifted_fraction", "qber"]].mean())
    print("\nE91 means\n", e91.groupby(["sweep", "level"])[["sifted_fraction", "qber", "chsh_s", "secure"]].mean())
    cols = [c for c in qrng.columns if c.endswith("_pass") or c == "all_passed"]
    print("\nQRNG passes out of 30\n", qrng.groupby("generator")[cols].sum().T)
    print(qrng.groupby("generator")[["fraction_of_ones", "shannon_entropy"]].mean())


if __name__ == "__main__":
    main()
