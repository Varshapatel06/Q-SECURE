"""QBER study: 30 seeded runs per point. Writes results/*.csv and figures/*.png"""
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from qkd.bb84 import run_bb84, theory_qber
from qkd.common import save_csv, QBER_LIMIT

RUNS, N = 30, 4000

def sweep(name, var, values, seed0):
    raw, mean, std = [], [], []
    for i, v in enumerate(values):
        rs = [run_bb84(N, seed=seed0 + i*1000 + k, **{var: float(v)}) for k in range(RUNS)]
        raw += [r.row() for r in rs]
        x = [r.qber for r in rs]
        mean.append(np.mean(x)); std.append(np.std(x, ddof=1))
    save_csv(f"results/{name}.csv", raw)
    return np.array(mean), np.array(std), raw

def finish(path, xl, yl, title):
    plt.xlabel(xl); plt.ylabel(yl); plt.title(title + "  (simulation)")
    plt.grid(alpha=.3); plt.legend(); plt.tight_layout()
    plt.savefig(path, dpi=160); plt.close()

for name, var, vals, label, seed, th in [
    ("qber_vs_noise", "noise", np.linspace(0, .20, 21), "Channel noise (%)", 10_000,
     lambda v: theory_qber(v, 0)),
    ("qber_vs_eve", "eve_fraction", np.linspace(0, 1, 21), "Qubits intercepted by Eve (%)",
     100_000, lambda v: theory_qber(0, v))]:
    m, s, raw = sweep(name, var, vals, seed)
    plt.figure(figsize=(7, 4.3))
    plt.errorbar(vals*100, m*100, s*100, fmt="o", capsize=3, label="mean ± SD, 30 runs")
    plt.plot(vals*100, th(vals)*100, label="theory")
    plt.axhline(QBER_LIMIT*100, color="red", ls="--", label="11% limit")
    finish(f"figures/{name}.png", label, "QBER (%)", name.replace("_", " "))
    keys = [np.mean([r["final_key_length"] for r in raw[i*RUNS:(i+1)*RUNS]])
            for i in range(len(vals))]
    if var == "noise":
        plt.figure(figsize=(7, 4.3))
        plt.plot(vals*100, keys, "o-", label="mean final key (bits)")
        finish("figures/final_key_vs_noise.png", label, "Final secret key (bits)",
               f"Key yield from {N} qubits")
        save_csv("results/key_yield.csv",
                 [{"noise": float(v), "mean_final_key_bits": float(k)} for v, k in zip(vals, keys)])

# How many bits must be sacrificed to detect Eve reliably?
samples = [10, 25, 50, 100, 200, 400, 800]
rows, TRIALS = [], 300
plt.figure(figsize=(7, 4.3))
for f in (0.0, 0.3, 0.6, 1.0):
    y = []
    for j, m in enumerate(samples):
        ab = 0
        for k in range(TRIALS):
            r = run_bb84(N, noise=.02, eve_fraction=f, sample_fraction=(m+.5)/2000,
                         seed=500_000 + int(f*10)*10_000 + j*1000 + k, postprocess=False)
            ab += r.status == "ABORT_QBER"
        y.append(ab/TRIALS)
        rows.append({"eve_fraction": f, "noise": .02, "target_sample": m,
                     "trials": TRIALS, "abort_probability": ab/TRIALS})
    plt.semilogx(samples, y, "o-", label=f"Eve {int(f*100)}%")
save_csv("results/detection_vs_sample.csv", rows)
finish("figures/detection_vs_sample.png", "Sample bits compared", "P(abort)",
       "Detection reliability, noise 2%")
for r in rows: print(r["eve_fraction"], r["target_sample"], round(r["abort_probability"], 3))
