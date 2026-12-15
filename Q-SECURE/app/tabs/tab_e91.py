import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

import adapters
import explain  # noqa: E402
from ui import header, source_note, verdict


def render(seed):
    header("E91 - entanglement and the CHSH Bell test",
           "Alice and Bob measure entangled pairs at different angles. Matching angles give the key; the others test entanglement (CHSH S).",
           "Without Eve S ≈ 2.83 (entanglement present = safe). With Eve S ≤ 2 (entanglement broken = attack).")
    c1, c2, c3 = st.columns(3)
    n = c1.slider("Entangled pairs", 500, 20000, 5000, 500, key="e9_n")
    noise = c2.slider("Channel noise", 0.0, 0.3, 0.0, 0.01, key="e9_noise")
    eve = c3.slider("Eve intercepts", 0.0, 1.0, 0.0, 0.05, key="e9_eve")
    if st.button("Run E91", type="primary", key="e9_run"):
        st.session_state["e91"] = adapters.call("run_e91", n_pairs=n, noise=noise, eve_prob=eve, seed=seed)
    if "e91" not in st.session_state:
        st.info("Press **Run E91**.")
        return
    r, src, warn = st.session_state["e91"]
    source_note(src, warn)
    explain.e91(r)
    m = st.columns(4)
    m[0].metric("CHSH S", f"{r['chsh_S']:.2f}")
    m[1].metric("Classical limit", "2.00")
    m[2].metric("Key length", r["key_length"])
    m[3].metric("Key QBER", f"{r['qber']:.1%}")
    if r["chsh_S"] > 2:
        st.success("S > 2: entanglement present - no attack detected.")
    else:
        st.error("S ≤ 2: entanglement broken - attack detected.")
    fig = go.Figure(go.Bar(x=["Measured S"], y=[r["chsh_S"]], marker_color="#34d399" if r["chsh_S"] > 2 else "#fb7185"))
    fig.add_hline(y=2, line_dash="dash", line_color="red", annotation_text="classical limit 2")
    fig.add_hline(y=2.83, line_dash="dot", line_color="green", annotation_text="quantum max 2.83")
    fig.update_layout(title="Bell (CHSH) test", yaxis=dict(range=[0, 3.1], title="S"))
    st.plotly_chart(fig, width="stretch")
    st.markdown("**Measured correlations E(Alice angle, Bob angle)**")
    st.plotly_chart(px.imshow(r["correlations"], color_continuous_scale=[[0, "#fb7185"], [0.5, "#0e1530"], [1, "#22d3ee"]], x=["π/4", "π/2", "3π/4"], y=["0", "π/4", "π/2"],
                              labels=dict(x="Bob angle", y="Alice angle", color="E"), zmin=-1, zmax=1,
                              text_auto=".2f"), width="stretch")
    st.caption("Key comes from the matching angles (π/4,π/4) and (π/2,π/2). CHSH uses Alice {0, π/2} and Bob {π/4, 3π/4}.")
