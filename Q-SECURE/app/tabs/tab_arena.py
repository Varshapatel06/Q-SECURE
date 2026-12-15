import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import adapters
from adapters import QBER_THRESHOLD
import explain  # noqa: E402
from ui import header, source_note, verdict, add_threshold

SCENARIOS = {
    "Normal": dict(noise=0.01, eve=0.0, desc="Clean channel, 1% natural noise."),
    "Noisy": dict(noise=0.07, eve=0.0, desc="Bad channel, 7% noise, no attacker. Error-prone but below the limit."),
    "Eve": dict(noise=0.01, eve=1.0, desc="Eve intercepts and resends every qubit."),
    "Eve on relay link": dict(noise=0.01, eve=0.0, desc="Eve taps the Relay 1 - Relay 2 fibre of the trusted-node network. That link's QBER jumps and it is rejected."),
    "Compromised relay": dict(noise=0.01, eve=0.0, desc="Relay 1 itself is dishonest: it forwards the key correctly but keeps a copy. "
                              "Every link's QBER stays normal, so QKD cannot detect this. Only trust in the relay protects you."),
}


def run_scenario(name, n, seed):
    s = SCENARIOS[name]
    if name == "Compromised relay":
        net, src, warn = adapters.call("run_network", n_bits=n, noise=s["noise"], compromised_relays=("Relay 1",), use_backup=False, seed=seed)
        worst = max((l for a in net["attempts"] for l in a["links"]), key=lambda l: l["qber"])
        return dict(Scenario=name, key_length=worst.get("key_length"), sifted=worst.get("sifted_length"), qber=worst["qber"],
                    errors=worst.get("errors"), delivered=net["delivered"], src=src, warn=warn, eve_links=[],
                    leaked_to=net.get("leaked_to") or [])
    if name == "Eve on relay link":
        net, src, warn = adapters.call("run_network", n_bits=n, noise=s["noise"], eve_links=("Relay 1-Relay 2",), use_backup=False, seed=seed)
        bad = max((l for a in net["attempts"] for l in a["links"]), key=lambda l: l["qber"])
        return dict(Scenario=name, key_length=bad.get("key_length"), sifted=bad.get("sifted_length"), qber=bad["qber"],
                    errors=bad.get("errors"), delivered=net["delivered"], src=src, warn=warn, eve_links=["Relay 1-Relay 2"], leaked_to=[])
    r, src, warn = adapters.call("run_bb84", n_bits=n, noise=s["noise"], eve_prob=s["eve"], seed=seed)
    return dict(Scenario=name, key_length=r["key_length"], sifted=r["sifted_length"], qber=r["qber"],
                errors=r["errors"], delivered=r["secure"], src=src, warn=warn, eve_links=[], leaked_to=[])


def render(seed):
    header("Attack & Defence Arena",
           "Pick a scenario, run it, and see how the defence (QBER check) responds. Then compare all scenarios.",
           "Noise raises QBER a little; Eve on a channel pushes it past 11% and triggers ATTACK. A compromised relay leaks the key with NO QBER change.")
    c1, c2 = st.columns([2, 1])
    name = c1.radio("Scenario", list(SCENARIOS), horizontal=True, key="ar_sc")
    n = c2.slider("Qubits", 200, 5000, 1000, 100, key="ar_n")
    st.caption(SCENARIOS[name]["desc"])
    b1, b2 = st.columns(2)
    if b1.button("Run scenario", type="primary", key="ar_run"):
        st.session_state.setdefault("arena", {})[name] = run_scenario(name, n, seed)
    if b2.button("Run all scenarios", key="ar_all"):
        st.session_state["arena"] = {k: run_scenario(k, n, seed) for k in SCENARIOS}
    res = st.session_state.get("arena", {})
    if name in res:
        r = res[name]
        source_note(r["src"], r["warn"])
        m = st.columns(4)
        m[0].metric("Key length", r["key_length"] if r["key_length"] is not None else "n/a")
        m[1].metric("Sifted length", r["sifted"] if r["sifted"] is not None else "n/a")
        m[2].metric("QBER", f"{r['qber']:.1%}")
        m[3].metric("Errors", r["errors"] if r["errors"] is not None else "n/a")
        verdict(r["qber"])
        if r.get("leaked_to"):
            st.error(f"KEY LEAKED to compromised relay {', '.join(r['leaked_to'])}. QBER looks normal, so the QKD check "
                     "cannot see this attack. Trusted-node networks are only as secure as their relays.")
        explain.arena(r)
    else:
        st.info("Press **Run scenario** (or **Run all scenarios**).")
    if len(res) >= 2:
        df = pd.DataFrame(res.values())
        fig = go.Figure(go.Bar(x=df["Scenario"], y=df["qber"], marker_color=["#fb7185" if q > QBER_THRESHOLD else "#f59e0b" if lk else "#34d399" for q, lk in zip(df["qber"], df["leaked_to"])],
                               text=[f"{q:.1%}" for q in df["qber"]], textposition="outside"))
        fig.update_layout(title="All scenarios compared", yaxis_title="QBER", yaxis_tickformat=".0%")
        st.plotly_chart(add_threshold(fig), width="stretch")
        st.dataframe(df[["Scenario", "key_length", "sifted", "errors", "qber"]].assign(
            Verdict=["ATTACK (QBER)" if q > QBER_THRESHOLD else "LEAKED (undetected)" if lk else "SAFE" for q, lk in zip(df["qber"], df["leaked_to"])]).rename(columns={"qber": "QBER"}),
            width="stretch", hide_index=True)
    if name in res:
        r = res[name]
        text, _, _ = adapters.call("make_report", results=dict(
            qber=r["qber"], delivered=r["delivered"] if name in ("Compromised relay", "Eve on relay link") else None,
            eve_links=r["eve_links"], leaked_to=r.get("leaked_to"), rng_passed=st.session_state.get("rng_passed"),
            chsh_S=st.session_state.get("e91", (dict(),))[0].get("chsh_S"),
            verdict="ATTACK" if r["qber"] > QBER_THRESHOLD or r.get("leaked_to") else "SAFE"))
        st.markdown("**Automatic security report**")
        st.code(text, language=None)
        st.download_button("Download report", text, f"security_report_{name.replace(' ', '_').lower()}.txt")
