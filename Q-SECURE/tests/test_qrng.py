import numpy as np

from qkd.qrng import run_qrng, run_tests


def test_fair_generator_passes():
    assert run_qrng(10000, seed=11)["all_passed"]


def test_biased_generator_fails():
    r = run_qrng(10000, p_one=0.7, seed=11)
    assert not r["all_passed"]
    assert not r["tests"]["frequency"]["passed"]


def test_alternating_bits_fool_frequency_but_not_others():
    r = run_tests(np.tile([0, 1], 5000))
    assert r["tests"]["frequency"]["passed"]
    assert not r["tests"]["runs"]["passed"]
    assert not r["tests"]["approximate_entropy"]["passed"]
