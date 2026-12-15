import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import adapters
import explain  # noqa: E402
from ui import header, source_note, verdict, bits, qber_bar


def render(seed):
    header("BB84 - the basic protocol",
           "Alice sends random bits in random bases; Bob measures in random bases; they keep only matching bases.",
           "About half the bits survive sifting. Turn Eve on and errors appear in the sifted key.")
    c1, c2, c3 = st.columns(3)
    n = c1.slider("Qubits sent", 20, 2000, 200, 10, key="bb_n")
    noise = c2.slider("Channel noise (bit-flip prob.)", 0.0, 0.30, 0.0, 0.01, key="bb_noise")
    eve = c3.slider("Eve intercepts (fraction of qubits)", 0.0, 1.0, 0.0, 0.05, key="bb_eve")
    if st.button("Run BB84", type="primary", key="bb_run"):
        st.session_state["bb84"] = adapters.call("run_bb84", n_bits=n, noise=noise, eve_prob=eve, seed=seed)
    if "bb84" not in st.session_state:
        st.info("Set the sliders and press **Run BB84**.")
        return
    r, src, warn = st.session_state["bb84"]
    source_note(src, warn)
    m = st.columns(5)
    m[0].metric("Qubits sent", r["n_bits"])
    m[1].metric("Sifted key length", r["sifted_length"], f"{r['sifted_length']/r['n_bits']:.0%} of sent", delta_color="off")
    m[2].metric("Sample compared", r["sample_size"])
    m[3].metric("Errors in sample", r["errors"])
    m[4].metric("QBER", f"{r['qber']:.1%}")
    verdict(r["qber"])
    explain.bb84(r)

    k = min(20, r["n_bits"])
    sym = {0: "+", 1: "×"}
    rows = pd.DataFrame({
        "Alice bit": r["alice_bits"][:k], "Alice basis": [sym[b] for b in r["alice_bases"][:k]],
        "Eve?": ["yes" if e else "-" for e in r["eve_active"][:k]],
        "Bob basis": [sym[b] for b in r["bob_bases"][:k]], "Bob result": r["bob_bits"][:k],
        "Bases match": ["✔ keep" if m else "✘ discard" for m in r["match"][:k]],
        "Error": ["ERROR" if (m and a != b) else "" for m, a, b in zip(r["match"][:k], r["alice_bits"][:k], r["bob_bits"][:k])],
    })
    st.markdown("**Step table (first 20 qubits)**")
    st.dataframe(rows, width="stretch", hide_index=True)
    st.markdown(f"**Alice's key:** `{bits(r['key_alice'])}`  \n**Bob's key:** `{bits(r['key_bob'])}`  \n"
                f"Final key length after the QBER sample was sacrificed: **{r['key_length']}** bits")
    g1, g2 = st.columns(2)
    fig = go.Figure(go.Pie(labels=["Kept (bases match)", "Discarded"], values=[r["sifted_length"], r["n_bits"] - r["sifted_length"]], hole=.4))
    fig.update_layout(title="Sifting", margin=dict(t=50, b=10))
    g1.plotly_chart(fig, width="stretch")
    g2.plotly_chart(qber_bar(["This run"], [r["qber"]], "QBER of this run"), width="stretch")
