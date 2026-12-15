import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import adapters
import explain  # noqa: E402
from ui import header, source_note


def _table(res):
    return pd.DataFrame([dict(Test=k, Value=round(float(v[0]), 4), Result="PASS" if v[1] else "FAIL") for k, v in res["tests"].items()])


def render(seed):
    header("QRNG - quantum random number generator",
           "Generate random bits (Hadamard gate + measurement, on the Qiskit Aer simulator) and check their statistical quality. "
           "Note: the simulator samples outcomes with a pseudo-random generator, so these bits model quantum randomness "
           "but are not certified physical randomness.",
           "A fair generator passes all 4 checks; a deliberately biased one fails.")
    c1, c2 = st.columns(2)
    n = c1.slider("Number of bits", 1000, 100000, 10000, 1000, key="rn_n")
    bias = c2.slider("Bias of the 'bad' generator (P of a 1)", 0.5, 0.9, 0.6, 0.01, key="rn_bias")
    if st.button("Run QRNG checks", type="primary", key="rn_run"):
        st.session_state["qrng"] = (adapters.call("run_qrng", n_bits=n, bias=0.5, seed=seed),
                                    adapters.call("run_qrng", n_bits=n, bias=bias, seed=seed))
    if "qrng" not in st.session_state:
        st.info("Press **Run QRNG checks**.")
        return
    (good, src, warn), (bad, _, _) = st.session_state["qrng"]
    source_note(src, warn)
    explain.qrng(good, bad)
    st.caption(f"Bit source: {good.get('source', 'unknown')}. Tests: frequency, runs, block frequency, entropy.")
    a, b = st.columns(2)
    for col, res, name in ((a, good, "Fair QRNG"), (b, bad, "Biased generator")):
        with col:
            st.markdown(f"#### {name}")
            (st.success if res["passed"] else st.error)("All checks passed" if res["passed"] else "Failed one or more checks")
            st.metric("Fraction of 1s", f"{res['ones_fraction']:.3f}")
            st.dataframe(_table(res), width="stretch", hide_index=True)
    fig = go.Figure()
    for res, name in ((good, "Fair QRNG"), (bad, "Biased")):
        ones = int(res["bits"].sum())
        fig.add_trace(go.Bar(name=name, x=["0s", "1s"], y=[len(res["bits"]) - ones, ones]))
    fig.update_layout(barmode="group", title="Count of 0s and 1s", yaxis_title="count")
    st.plotly_chart(fig, width="stretch")
    st.session_state["rng_passed"] = good["passed"]
    st.download_button("Download test results (CSV)", pd.concat([_table(good).assign(generator="fair"), _table(bad).assign(generator="biased")]).to_csv(index=False), "qrng_tests.csv", "text/csv")
