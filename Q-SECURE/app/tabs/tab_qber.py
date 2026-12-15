import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import adapters
import explain  # noqa: E402
from ui import header, source_note, add_threshold


def render(seed):
    header("QBER study - noise vs. eavesdropping",
           "Measure how QBER grows with channel noise and with Eve's activity, repeating each point many times.",
           "Noise adds roughly its own probability as QBER; full Eve adds ~25%. Both can cross the 11% line - "
           "that is why QBER alone cannot always tell noise from Eve.")
    c1, c2, c3 = st.columns(3)
    kind = c1.radio("Sweep", ["noise", "eve"], format_func=lambda k: "QBER vs noise" if k == "noise" else "QBER vs Eve", horizontal=True)
    n = c2.slider("Qubits per run", 200, 5000, 1000, 100, key="qb_n")
    rep = c3.slider("Repeats per point", 5, 50, 30, key="qb_rep")
    other = st.slider("Fixed noise level during the Eve sweep" if kind == "eve" else "Fixed Eve fraction during the noise sweep",
                      0.0, 0.3 if kind == "eve" else 1.0, 0.0, 0.01, key="qb_other")
    if st.button("Run sweep", type="primary", key="qb_run"):
        kw = dict(kind=kind, n_bits=n, repeats=rep, seed=seed)
        kw.update(noise=other) if kind == "eve" else kw.update(eve_prob=other)
        with st.spinner("Running..."):
            st.session_state["qber"] = (adapters.call("qber_sweep", **kw), kind)
    if "qber" not in st.session_state:
        st.info("Press **Run sweep**.")
        return
    (rows, src, warn), kind = st.session_state["qber"]
    source_note(src, warn)
    df = pd.DataFrame(rows)
    explain.qber_study(df, kind)
    agg = df.groupby("setting")["qber"].agg(["mean", "std"]).reset_index()
    x = agg["setting"]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=agg["mean"], mode="lines+markers", name="mean QBER",
                             error_y=dict(type="data", array=agg["std"].fillna(0))))
    theory = x if kind == "noise" else 0.25 * x
    fig.add_trace(go.Scatter(x=x, y=theory, mode="lines", name="theory", line=dict(dash="dot")))
    fig.update_layout(title=f"QBER vs {'channel noise' if kind == 'noise' else 'fraction of qubits Eve intercepts'} (mean ± std)",
                      xaxis_title="noise probability" if kind == "noise" else "Eve fraction", yaxis_title="QBER",
                      xaxis_tickformat=".0%", yaxis_tickformat=".0%")
    st.plotly_chart(add_threshold(fig), width="stretch")
    st.markdown("**Summary table**")
    st.dataframe(agg.rename(columns={"setting": "setting", "mean": "mean QBER", "std": "std dev"}), width="stretch", hide_index=True)
    st.download_button("Download raw data (CSV)", df.to_csv(index=False), f"qber_vs_{kind}_raw.csv", "text/csv")
