import streamlit as st

import adapters
from adapters import QBER_THRESHOLD
import explain  # noqa: E402
from ui import header, source_note

DEFAULT = "Patient ID 4821 | Dx: Type 2 diabetes | HbA1c 7.9% | Plan: metformin 500 mg twice daily, review in 3 months."


def render(seed):
    header("Secure message - hospital scenario",
           "Use the quantum-distributed key to encrypt a patient report and send it through the relays.",
           "With a clean network Bob reads the exact message. If an attack is detected the message is NOT sent.")
    msg = st.text_area("Patient report (Alice, Hospital A)", DEFAULT, key="ms_text")
    c1, c2, c3 = st.columns(3)
    mode = c1.radio("Cipher", ["XOR", "AES"], horizontal=True, key="ms_mode", help="XOR = key-stream XOR (educational). AES = AES-256-GCM with a key derived from the quantum key.")
    eve = c2.checkbox("Eve taps the link Relay 1 - Relay 2", key="ms_eve")
    off = c3.checkbox("Switch Relay 2 off", key="ms_off")
    backup = st.checkbox("Allow backup route via Relay 3", False, key="ms_backup")
    if st.button("Send securely", type="primary", key="ms_run"):
        net, src, warn = adapters.call("run_network", noise=0.01, failed_relays=("Relay 2",) if off else (),
                                       eve_links=("Relay 1-Relay 2",) if eve else (), use_backup=backup, seed=seed)
        out = dict(net=net, src=src, warn=warn, msg=msg, mode=mode)
        attack = net["worst_qber"] > QBER_THRESHOLD
        if net["delivered"]:
            key = net["bob_key"]
            cipher, _, _ = adapters.call("encrypt", message=msg, key_bits=net["alice_key"], mode=mode)
            plain, _, _ = adapters.call("decrypt", cipher=cipher, key_bits=key, mode=mode)
            out.update(cipher=cipher, plain=plain)
        out["attack"] = attack
        st.session_state["msg"] = out
    o = st.session_state.get("msg")
    if not o:
        st.info("Press **Send securely**.")
        return
    source_note(o["src"], o["warn"])
    explain.message(o)
    net = o["net"]
    if "cipher" not in o:
        if o["attack"]:
            st.error("Attack detected, message NOT sent. (QBER on a link is above 11%.)")
        else:
            st.error("Key could not reach Bob (relay failure). Message NOT sent.")
        return
    if o["attack"]:
        st.warning("Attack detected on a link - that link was rejected and the key was rerouted. Message sent over the safe route.")
    st.markdown("**Route:** " + " → ".join(net["path"]))
    st.markdown("**What the network sees (ciphertext, hex):**")
    st.code(o["cipher"].hex()[:240] + ("…" if len(o["cipher"]) > 120 else ""))
    st.markdown("**What Bob decrypts (Hospital B):**")
    st.code(o["plain"])
    if o["plain"] == o["msg"]:
        st.success("Bob received the exact same message.")
    else:
        st.error("Decrypted message differs from the original!")
