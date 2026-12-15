from qkd.b92 import run_b92


def test_ideal_keeps_quarter_with_no_errors():
    r = run_b92(20000, sample_fraction=1.0, seed=1)
    assert abs(r["sifted_fraction"] - 0.25) < 0.015
    assert r["qber"] == 0.0 and r["secure"]


def test_keys_match_without_eve():
    r = run_b92(4000, seed=2)
    assert r["alice_key"] and r["alice_key"] == r["bob_key"]


def test_full_eve_is_detected():
    r = run_b92(20000, eve_fraction=1.0, sample_fraction=1.0, seed=3)
    assert abs(r["qber"] - 1 / 3) < 0.02
    assert abs(r["sifted_fraction"] - 0.375) < 0.015
    assert not r["secure"] and r["alice_key"] == []


def test_noise_matches_theory():
    r = run_b92(40000, noise=0.05, sample_fraction=1.0, seed=4)
    assert abs(r["qber"] - 0.1 / 1.1) < 0.012


def test_seed_reproduces():
    assert run_b92(500, eve_fraction=0.5, seed=7) == run_b92(500, eve_fraction=0.5, seed=7)
