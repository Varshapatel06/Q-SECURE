"""One place that decides: real code from Members 1-3, or the demo engine.

For every function we try `qkd.<module>.<function>`. If it is missing (not pushed yet)
or crashes, we fall back to demo_engine so the website never goes blank on demo day.
The expected inputs/outputs are in docs/INTERFACE.md. If a teammate names things
differently, change ONLY the MAP below (or wrap their function here).
Set env var QSECURE_FORCE_DEMO=1 to always use the demo engine.
"""
import importlib
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (str(ROOT), str(ROOT / "app")):
    if p not in sys.path:
        sys.path.insert(0, p)

import demo_engine as demo  # noqa: E402

QBER_THRESHOLD = demo.QBER_THRESHOLD

# function name -> (module in qkd/, owner)
# Every name goes through qkd/api.py, which calls each member's real module and converts the output.
MAP = {
    "run_bb84": ("api", "M1 (qkd/bb84.py)"), "qber_sweep": ("api", "M1 (qkd/bb84.py)"),
    "run_b92": ("api", "M2 (qkd/b92.py)"), "run_e91": ("api", "M2 (qkd/e91.py)"), "run_qrng": ("api", "M2 (qkd/qrng.py)"),
    "run_network": ("api", "M3 (qkd/network.py)"), "encrypt": ("api", "M3 (qkd/cipher.py)"),
    "decrypt": ("api", "M3 (qkd/cipher.py)"), "make_report": ("api", "M3 (qkd/report.py)"),
}


def _real(name):
    if os.environ.get("QSECURE_FORCE_DEMO"):
        return None
    try:
        mod = importlib.import_module(f"qkd.{MAP[name][0]}")
        return getattr(mod, name)
    except Exception:
        return None


def call(name, **kwargs):
    """Returns (result, source, warning). source is 'real' or 'demo'."""
    fn = _real(name)
    if fn is not None:
        try:
            return fn(**kwargs), "real", None
        except Exception as e:  # real code crashed -> keep the site alive
            res = getattr(demo, name)(**kwargs)
            return res, "demo", f"qkd.{MAP[name][0]}.{name} failed ({type(e).__name__}: {e}); showing demo engine."
    return getattr(demo, name)(**kwargs), "demo", None


_SMOKE = dict(run_bb84=dict(n_bits=400, seed=1), qber_sweep=None, run_b92=dict(n_bits=400, seed=1),
              run_e91=dict(n_pairs=400, seed=1), run_qrng=dict(n_bits=256), run_network=dict(seed=1),
              encrypt=None, decrypt=None, make_report=dict(results=dict(qber=0.01)))


def status():
    """Which functions are wired to real code, plus a runtime check: each one is actually executed once."""
    rows = []
    for n, (m, o) in MAP.items():
        row = dict(function=n, owner=o, using="real" if _real(n) else "demo", runtime_check="not run")
        kw = _SMOKE.get(n)
        if row["using"] == "real" and kw is not None:
            try:
                _, src, warn = call(n, **kw)
                row["runtime_check"] = "ok" if src == "real" else f"FELL BACK TO DEMO: {warn}"
            except Exception as e:
                row["runtime_check"] = f"ERROR: {type(e).__name__}: {e}"
        rows.append(row)
    return rows
