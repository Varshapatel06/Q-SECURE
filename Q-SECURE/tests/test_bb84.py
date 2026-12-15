"""Run: python test_bb84.py   (or pytest)"""
import numpy as np
from qkd.bb84 import run_bb84, theory_qber

N = 200_000
def q(**kw): return run_bb84(N, seed=7, postprocess=False, **kw)

def test_no_eve_zero_error(): assert q().true_qber == 0
def test_full_eve_25pct():    assert abs(q(eve_fraction=1).true_qber - .25) < .005
def test_half_sifted():       assert abs(q().sifted_length/N - .5) < .005
def test_noise_and_eve_formula():
    for p, f in [(.03, 0), (0, .4), (.05, .5), (.1, 1)]:
        assert abs(q(noise=p, eve_fraction=f).true_qber - theory_qber(p, f)) < .005
def test_attack_blocks_key():
    r = run_bb84(seed=3, eve_fraction=1)
    assert r.status == "ABORT_QBER" and r.final_key == b""
def test_keys_identical_under_noise():
    for seed in range(100):
        r = run_bb84(noise=.04, seed=seed)
        if r.status == "SAFE": assert r.final_key == r.bob_key and r.final_key
def test_reproducible():
    assert run_bb84(seed=9).final_key == run_bb84(seed=9).final_key

if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f(); print("PASS", name)
