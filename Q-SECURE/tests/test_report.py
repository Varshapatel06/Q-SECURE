"""M3: rule-based security report tests."""
from qkd.bb84 import run_bb84
from qkd.network import simulate_network
from qkd.report import security_report, to_markdown


def test_verdicts_follow_qber():
    assert security_report(run_bb84(4000, seed=1))["verdict"] == "SAFE"
    assert security_report(run_bb84(4000, noise=0.07, seed=1))["verdict"] == "WARNING"
    rep = security_report(run_bb84(4000, eve_fraction=1.0, seed=1))
    assert rep["verdict"] == "ATTACK" and any("25%" in f for f in rep["findings"])


def test_baseline_comparison_is_reported():
    base = run_bb84(4000, seed=1)
    rep = security_report(run_bb84(4000, eve_fraction=1.0, seed=1), baseline=base)
    assert any("baseline" in f for f in rep["findings"])


def test_network_and_e91_and_qrng_rules():
    assert security_report(simulate_network(compromised={"R1"}, seed=1))["verdict"] == "ATTACK"
    assert security_report(simulate_network(disabled={"R2"}, seed=1))["verdict"] == "WARNING"
    assert security_report({"protocol": "E91", "qber": 0.0, "extra": {"chsh": -2.81}})["verdict"] == "SAFE"
    assert security_report({"protocol": "E91", "qber": 0.25, "extra": {"chsh": 1.4}})["verdict"] == "ATTACK"
    qr = {"protocol": "QRNG", "extra": {"tests": [{"name": "frequency", "passed": True}, {"name": "runs", "passed": False}]}}
    assert security_report(qr)["verdict"] == "WARNING"


def test_markdown_export():
    md = to_markdown(security_report(run_bb84(1000, eve_fraction=1.0, seed=1), scenario="Eavesdropping"), {"QBER": "25%"})
    assert md.startswith("# Security report: BB84 (Eavesdropping)") and "## Recommendations" in md
