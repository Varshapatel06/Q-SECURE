"""Small shared UI helpers."""
import streamlit as st
import plotly.graph_objects as go

from adapters import QBER_THRESHOLD

LABEL = "Simulation, not real quantum hardware."


def header(title, objective=None, learn=None):
    from explain import panel
    panel(title)
    st.caption("🧪 " + LABEL)


def source_note(source, warning=None):
    if warning:
        st.error(warning)
    st.markdown(f"<div class='engine'>Computed by: {'team protocol code (qkd/)' if source == 'real' else 'demo engine'}</div>",
                unsafe_allow_html=True)


def verdict(qber, threshold=QBER_THRESHOLD):
    if qber > threshold:
        cls, v, msg = "attack", "ATTACK DETECTED", f"QBER {qber:.1%} is above the {threshold:.0%} limit. The key is discarded."
    elif qber > 0.05:
        cls, v, msg = "warn", "NOISY CHANNEL", f"QBER {qber:.1%} is below {threshold:.0%}: usable after error correction, but investigate."
    else:
        cls, v, msg = "safe", "SECURE", f"QBER {qber:.1%} is within normal levels. The key is accepted."
    st.markdown(f"<div class='verdict {cls}'><b class='v'>{v}</b>{msg}</div>", unsafe_allow_html=True)


def add_threshold(fig, y=QBER_THRESHOLD, text="11% security limit"):
    fig.add_hline(y=y, line_dash="dash", line_color="#ef4444", annotation_text=text, annotation_position="top left",
                  annotation_font_color="#f87171")
    return fig


def bits(arr, n=64):
    s = "".join(str(int(b)) for b in arr[:n])
    return s + ("…" if len(arr) > n else "")


def qber_bar(labels, values, title="QBER"):
    fig = go.Figure(go.Bar(x=labels, y=values, marker_color=["#ef4444" if v > QBER_THRESHOLD else "#22c55e" for v in values],
                           marker_line_width=0))
    fig.update_layout(title=title, yaxis_title="QBER", yaxis_tickformat=".0%", margin=dict(t=50, b=20))
    return add_threshold(fig)
