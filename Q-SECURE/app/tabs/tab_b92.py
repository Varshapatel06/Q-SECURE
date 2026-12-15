import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import adapters
import explain  # noqa: E402
from ui import header, source_note, verdict, qber_bar


def render(seed):
    header("B92 - two-state protocol",
           "Alice sends only |0> (bit 0) or |+> (bit 1). Bob keeps only the 'sure' results.",
           "Only ~25% of bits are kept (BB84 keeps ~50%), but the key is still correct without Eve.")
    c1, c2, c3 = st.columns(3)
    n = c1.slider("Qubits sent", 100, 3000, 1000, 100, key="b9_n")
    noise = c2.slider("Channel noise", 0.0, 0.3, 0.0, 0.01, key="b9_noise")
    eve = c3.slider("Eve intercepts", 0.0, 1.0, 0.0, 0.05, key="b9_eve")
    if st.button("Run B92 and BB84", type="primary", key="b9_run"):
        st.session_state["b92"] = (adapters.call("run_b92", n_bits=n, noise=noise, eve_prob=eve, seed=seed),
                                   adapters.call("run_bb84", n_bits=n, noise=noise, eve_prob=eve, seed=seed))
    if "b92" not in st.session_state:
        st.info("Press **Run B92 and BB84** to compare them on the same settings.")
        return
    (b, src, warn), (bb, _, _) = st.session_state["b92"]
    source_note(src, warn)
    m = st.columns(4)
    m[0].metric("B92 kept", b["sifted_length"], f"{b['sifted_length']/b['n_bits']:.0%}", delta_color="off")
    m[1].metric("BB84 kept", bb["sifted_length"], f"{bb['sifted_length']/bb['n_bits']:.0%}", delta_color="off")
    m[2].metric("B92 QBER", f"{b['qber']:.1%}")
    m[3].metric("BB84 QBER", f"{bb['qber']:.1%}")
    verdict(b["qber"])
    explain.b92(b, bb)
    g1, g2 = st.columns(2)
    fig = go.Figure(go.Bar(x=["B92", "BB84"], y=[b["sifted_length"], bb["sifted_length"]], marker_color=["#22d3ee", "#a78bfa"]))
    fig.update_layout(title="Key bits kept (same qubits sent)", yaxis_title="bits")
    g1.plotly_chart(fig, width="stretch")
    g2.plotly_chart(qber_bar(["B92", "BB84"], [b["qber"], bb["qber"]], "QBER comparison"), width="stretch")
    st.markdown("**Protocol steps**")
    st.dataframe(pd.DataFrame([
        ["1", "Alice picks a bit: 0 -> |0>, 1 -> |+>"],
        ["2", "Bob measures in a random basis (Z or X)"],
        ["3", "Z gives '1' -> Alice must have sent |+> (bit 1). X gives '-' -> Alice sent |0> (bit 0). Other results are inconclusive and dropped."],
        ["4", "Compare a sample -> QBER, same 11% rule as BB84"]], columns=["Step", "What happens"]),
        width="stretch", hide_index=True)
