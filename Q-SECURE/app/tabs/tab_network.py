import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import adapters
import explain  # noqa: E402
from ui import header, source_note, add_threshold

RELAYS = ["Relay 1", "Relay 2", "Relay 3"]
LINKS = ["Alice-Relay 1", "Relay 1-Relay 2", "Relay 2-Bob", "Alice-Relay 3", "Relay 3-Bob"]


def render(seed):
    header("Trusted-node network",
           "Alice → Relay 1 → Relay 2 → Bob. Each link makes its own BB84 key; relays unlock and re-lock Alice's key hop by hop.",
           "Switch a relay off: the key reroutes via Relay 3 (if backup is on) or fails. Put Eve on a link: its QBER jumps and the link is rejected.")
    st.info("Assumption: every relay is **trusted** - it sees the key in plain form. A compromised relay leaks it and QBER cannot detect that.")
    c1, c2 = st.columns(2)
    failed = c1.multiselect("Switch relays OFF", RELAYS, key="nw_failed")
    eve = c2.multiselect("Eve on link", LINKS, key="nw_eve")
    c3, c4, c5 = st.columns(3)
    comp = c3.multiselect("Compromised (leaking) relays", RELAYS, key="nw_comp")
    noise = c4.slider("Noise on every link", 0.0, 0.1, 0.01, 0.005, key="nw_noise")
    backup = c5.checkbox("Backup route via Relay 3", True, key="nw_backup")
    if st.button("Run network", type="primary", key="nw_run"):
        st.session_state["net"] = adapters.call("run_network", noise=noise, failed_relays=tuple(failed), eve_links=tuple(eve),
                                                compromised_relays=tuple(comp), use_backup=backup, seed=seed)
    if "net" not in st.session_state:
        st.info("Press **Run network**.")
        return
    r, src, warn = st.session_state["net"]
    source_note(src, warn)
    explain.network(r)
    if r["delivered"]:
        st.success("Key delivered: " + " → ".join(r["path"]) + f"  |  keys match: {r.get('key_match')}")
        if r.get("leak_note"):
            st.warning(r["leak_note"])
    else:
        st.error("Key could NOT reach Bob.")
    rows = []
    for i, a in enumerate(r["attempts"], 1):
        for l in a["links"]:
            rows.append({"Route": f"Route {i}", "Link": l["link"], "QBER": f"{l['qber']:.1%}", "Key bits": l["key_length"],
                         "Link status": "accepted" if l["accepted"] else "REJECTED"})
    st.markdown("**Per-link results**")
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
    for i, a in enumerate(r["attempts"], 1):
        st.write(f"Route {i} ({' → '.join(a['path'])}): **{'OK' if a['ok'] else 'failed'}** - {a['reason']}")
    fig = go.Figure(go.Bar(x=[x["Link"] + " (R" + x["Route"][-1] + ")" for x in rows],
                           y=[float(x["QBER"].rstrip("%")) / 100 for x in rows],
                           marker_color=["#fb7185" if x["Link status"] != "accepted" else "#34d399" for x in rows]))
    fig.update_layout(title="QBER per link", yaxis_tickformat=".0%", yaxis_title="QBER")
    st.plotly_chart(add_threshold(fig), width="stretch")
    if r.get("trace"):
        with st.expander("Hop-by-hop key forwarding"):
            for t in r["trace"]:
                st.write("• " + t)
