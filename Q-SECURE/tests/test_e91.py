from math import sqrt

from qkd.e91 import run_e91


def test_no_eve_violates_bell():
    r = run_e91(20000, seed=1)
    assert abs(r["chsh_s"] - 2 * sqrt(2)) < 0.1
    assert r["qber"] == 0.0 and r["secure"]
    assert r["alice_key"] == r["bob_key"]


def test_full_eve_breaks_entanglement():
    r = run_e91(20000, eve_fraction=1.0, sample_fraction=1.0, seed=2)
    assert abs(r["chsh_s"] - sqrt(2)) < 0.1
    assert r["chsh_s"] <= 2
    assert abs(r["qber"] - 0.25) < 0.025
    assert not r["secure"] and r["alice_key"] == []


def test_key_fraction():
    r = run_e91(20000, seed=3)
    assert abs(r["sifted_fraction"] - 2 / 9) < 0.015


def test_noise_lowers_s():
    r = run_e91(30000, noise=0.05, sample_fraction=1.0, seed=4)
    assert abs(r["chsh_s"] - 2 * sqrt(2) * 0.9) < 0.1
    assert abs(r["qber"] - 0.05) < 0.01


def test_too_few_pairs_is_not_secure():
    assert not run_e91(3, seed=5)["secure"]
