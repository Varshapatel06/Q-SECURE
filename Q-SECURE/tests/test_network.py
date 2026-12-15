"""M3: trusted-node network tests."""
from qkd.network import simulate_network


def test_chain_delivers_identical_key():
    r = simulate_network("chain", seed=1)
    assert r["status"] == "delivered" and r["delivered"] and r["bob_key"] == r["session_key"]
    assert r["path"] == ["Alice", "R1", "R2", "Bob"] and r["trusted_nodes"] == ["R1", "R2"]
    assert len(r["hops"]) == 3 and all(l["status"] == "ok" for l in r["links"])


def test_failed_relay_breaks_the_chain():
    r = simulate_network("chain", disabled={"R1"}, seed=1)
    assert r["status"] == "failed" and r["path"] is None and not r["delivered"]
    assert any("R1 failed" in l["status"] for l in r["links"])


def test_mesh_reroutes_around_a_failed_relay():
    r = simulate_network("mesh", disabled={"R1"}, seed=1)
    assert r["status"] == "delivered" and r["path"] == ["Alice", "R3", "Bob"]


def test_eve_on_a_link_is_detected_and_avoided():
    r = simulate_network("mesh", eve_links={"R1-R2"}, seed=2)
    bad = next(l for l in r["links"] if l["link"] == "R1-R2")
    assert bad["status"].startswith("aborted") and bad["qber"] > 0.11
    assert r["status"] == "delivered" and "R2" not in r["path"]


def test_eve_on_the_only_route_stops_delivery():
    r = simulate_network("chain", eve_links={"R2-Bob"}, seed=3)
    assert r["status"] == "failed"


def test_compromised_relay_leaks_silently():
    r = simulate_network("chain", compromised={"R2"}, seed=4)
    assert r["delivered"] and r["status"] == "delivered_but_leaked" and r["leaked_to"] == ["R2"]
    assert all(l["status"] == "ok" for l in r["links"])        # QKD itself sees nothing wrong


def test_reproducible():
    a, b = simulate_network("mesh", seed=9), simulate_network("mesh", seed=9)
    assert a["session_key"] == b["session_key"] and a["path"] == b["path"]
