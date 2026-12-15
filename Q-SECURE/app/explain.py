"""Plain-language explanations for every tab: the flow, what you set, what the simulation does, how to read it,
and an interpretation of each result with the next step."""
import streamlit as st

THRESHOLD = 0.11

EXPLAIN = {
    "bb84": dict(
        purpose="Alice and Bob create a shared secret key by sending single qubits. If anyone measures the qubits on the way, errors appear.",
        flow=["Alice prepares qubits", "Quantum channel (Eve?)", "Bob measures", "Compare bases publicly", "Keep matching bases (sifting)",
              "Check errors on a sample (QBER)", "Error correction + privacy amplification", "Final shared key"],
        you_set=["<b>Qubits sent</b>: how many qubits Alice sends.", "<b>Channel noise</b>: chance a bit flips by accident in transit.",
                 "<b>Eve intercepts</b>: fraction of qubits an eavesdropper measures and re-sends."],
        does=["Alice picks a random bit and a random basis (+ or ×) for every qubit.",
              "Bob measures each qubit in his own random basis. Same basis → he gets Alice's bit; different basis → 50/50 random.",
              "They announce only their bases and keep the positions where the bases match (≈ half).",
              "They reveal a random 25% of the kept bits to count mismatches (QBER), then throw those bits away.",
              "If QBER ≤ 11%: Cascade fixes the remaining errors and hashing (privacy amplification) shortens the key so Eve knows nothing about it."],
        read=["<b>Sifted key ≈ 50%</b> of qubits: normal, because bases match half the time.",
              "<b>QBER 0%</b>: clean channel. <b>Noise p</b> gives QBER ≈ p.",
              "<b>Eve on every qubit gives QBER ≈ 25%</b>: she guesses the wrong basis half the time, then Bob gets a wrong bit half the time.",
              "<b>QBER > 11%</b>: no secret key is possible; the key is discarded."]),
    "qber": dict(
        purpose="A systematic study: how the error rate grows with channel noise and with eavesdropping, averaged over many runs.",
        flow=["Choose what to vary", "Run BB84 30× per setting", "Average QBER ± spread", "Compare with theory", "Find where it crosses 11%"],
        you_set=["<b>What to vary</b>: channel noise or Eve's intercept fraction.", "<b>Qubits per run</b> and <b>repeats</b> per setting."],
        does=["Runs BB84 many times at each setting with different random seeds.",
              "Records the QBER of every run and plots the mean with error bars (standard deviation).",
              "Draws the theory line: noise p → QBER = p; Eve fraction f → QBER = f/4."],
        read=["Points on the theory line → the simulation behaves as physics predicts.",
              "Where the curve crosses the <b>red 11% line</b>, keys stop being secure.",
              "Noise and Eve both raise QBER the same way, so <b>QBER alone cannot tell them apart</b>: every error is treated as possible eavesdropping."]),
    "b92": dict(
        purpose="A simpler protocol that uses only two quantum states instead of four. Compared side by side with BB84.",
        flow=["Alice sends |0⟩ (bit 0) or |+⟩ (bit 1)", "Bob measures in a random basis", "Keep only conclusive results", "Check errors (QBER)", "Key"],
        you_set=["<b>Qubits</b>, <b>channel noise</b> and <b>Eve's fraction</b> (the same settings are run through BB84 for comparison)."],
        does=["The two states are not perfectly distinguishable, so Bob can only be sure sometimes:",
              "Z basis result 1 → Alice must have sent |+⟩ (bit 1). X basis result − → Alice must have sent |0⟩ (bit 0).",
              "All other results are inconclusive and discarded. Runs on Qiskit Aer circuits."],
        read=["<b>B92 keeps ≈ 25%</b> of qubits vs <b>≈ 50% for BB84</b>: simpler, but wastes more.",
              "With Eve the QBER rises (≈ 33% at full attack) <b>and</b> the kept fraction rises above 25%: both are warning signs."]),
    "e91": dict(
        purpose="Uses entangled pairs. A Bell (CHSH) test proves the pairs are still entangled, which means no one measured them.",
        flow=["Source creates entangled pairs", "Alice and Bob measure at random angles", "Equal angles → key bits",
              "Other angles → CHSH value S", "S > 2 → entanglement intact"],
        you_set=["<b>Number of pairs</b>, <b>channel noise</b> and <b>Eve's fraction</b>."],
        does=["Alice measures at 0°, 45° or 90°; Bob at 45°, 90° or 135° (chosen at random).",
              "When both pick the same angle, their results agree: these become key bits.",
              "Four other angle pairs are combined into S = E(0,45) − E(0,135) + E(90,45) + E(90,135)."],
        read=["<b>S ≈ 2.83</b> (= 2√2): genuinely quantum correlations; nobody measured the pairs.",
              "<b>Classical limit is 2</b>: S ≤ 2 means entanglement was destroyed, e.g. by Eve measuring. Reject the key.",
              "Heatmap: correlation for each angle pair (blank = not used by the protocol)."]),
    "qrng": dict(
        purpose="Generates random bits from a quantum measurement and checks their statistical quality.",
        flow=["Qubit starts in |0⟩", "Hadamard gate → 50/50 superposition", "Measure → 0 or 1", "Repeat N times", "Statistical tests"],
        you_set=["<b>Number of bits</b>, and a <b>bias</b> for a deliberately bad comparison generator."],
        does=["Builds the bits from simulated measurements of a qubit in superposition (Qiskit Aer).",
              "Runs NIST SP 800-22 style tests: frequency, block frequency, runs, approximate entropy, plus Shannon entropy.",
              "Runs the same tests on a biased generator to show that the tests catch bad randomness."],
        read=["Each test gives a <b>p-value</b>; ≥ 0.01 = PASS (no detectable pattern).",
              "The fair generator should pass; the biased one should fail.",
              "<b>Note:</b> the simulator itself uses a pseudo-random generator, so these bits model quantum randomness but are not certified."]),
    "network": dict(
        purpose="QKD works over one link only. Trusted relays pass the key along, link by link, to reach a distant receiver.",
        flow=["Every link runs BB84", "Reject links with QBER > 11%", "Pick a working route", "Forward the key hop by hop", "Bob receives the key"],
        you_set=["<b>Channel noise</b>, <b>failed relays</b>, <b>links Eve attacks</b>, and whether a <b>backup route</b> exists."],
        does=["Links: Alice–Relay 1–Relay 2–Bob (main) and Alice–Relay 3–Bob (backup). Each link makes its own key with BB84.",
              "Alice locks her key with link key 1; Relay 1 unlocks it and re-locks with link key 2; and so on to Bob.",
              "A link with QBER > 11% is rejected; a failed relay removes its links; if the main route breaks, the backup is tried."],
        read=["<b>Link table</b>: each link's QBER and whether it was accepted.",
              "<b>Route</b>: the path the key actually took.",
              "Every relay on the route <b>sees the key</b>, so it must be trusted. A dishonest relay cannot be detected by QBER."]),
    "message": dict(
        purpose="The application: a hospital sends a patient report to another branch, encrypted with the key produced by QKD.",
        flow=["Build a key over the network", "Security check (QBER)", "Encrypt the report with the key", "Send only the ciphertext", "Bob decrypts"],
        you_set=["<b>Message</b>, <b>cipher</b> (XOR or AES-256), whether there is an <b>attack</b> or a <b>failed relay</b>, and the <b>backup route</b>."],
        does=["The trusted-node network produces a key shared by Alice and Bob.",
              "If no safe route exists, the message is <b>not sent</b>.",
              "Otherwise Alice encrypts the report, only the unreadable ciphertext travels, and Bob decrypts with his copy of the key."],
        read=["<b>Ciphertext</b>: what an eavesdropper would see (meaningless without the key).",
              "<b>Decrypted text</b> should match the original exactly.",
              "<b>\"NOT sent\"</b> is a success: the security check stopped a compromised key from being used."]),
    "arena": dict(
        purpose="Run attack and defence scenarios and compare how the security check responds to each.",
        flow=["Pick a scenario", "Run the protocol", "Measure QBER, errors, delivery", "Compare with the normal channel", "Automatic security report"],
        you_set=["<b>Scenario</b>: Normal, Noisy, Eve, or a compromised link; <b>number of qubits</b>."],
        does=["Runs BB84 (or the relay network for the compromised-link case) with the scenario's settings.",
              "<b>Run all scenarios</b> puts every QBER on one chart against the 11% line.",
              "A rule-based report states the verdict, findings and recommendations; you can download it."],
        read=["Bars <b>under 11%</b> = key accepted; <b>over 11%</b> = attack detected, key discarded.",
              "Noise raises QBER a little; Eve pushes it to ≈ 25%.",
              "Read the report's <b>recommendations</b> for what Alice and Bob should do next."]),
}

# Detail shown when a step is clicked (one entry per step, same order as "flow").
DETAILS = {
    "bb84": [
        "Alice flips two coins per qubit: one for the <b>bit</b> (0/1) and one for the <b>basis</b> (+ or ×). "
        "+0 = |0⟩, +1 = |1⟩, ×0 = |+⟩, ×1 = |−⟩.",
        "The qubit travels to Bob. If Eve is on, she measures it in a <b>random</b> basis and sends a new qubit matching "
        "what she saw. Wrong basis (50% of the time) = she sends the wrong state. Noise flips some bits at random.",
        "Bob also picks a random basis. Same basis as Alice → he reads her bit exactly. Different basis → quantum "
        "mechanics gives him a coin-flip result.",
        "Over a normal (public) channel they announce <b>which basis</b> they used for each qubit, never the bit value. "
        "Eve can hear this, but it tells her nothing about the bits.",
        "They keep only positions where the bases matched (about half). These bits should be identical.",
        "They reveal a random 25% of the kept bits and count mismatches: that is the <b>QBER</b>. Those revealed bits are "
        "then thrown away. QBER > 11% → abort.",
        "<b>Cascade</b> compares parities of blocks to find and fix the remaining errors; a hash check confirms both keys "
        "match. <b>Privacy amplification</b> hashes the key into a shorter one so Eve's partial knowledge becomes useless.",
        "Alice and Bob now hold the same secret key, ready to encrypt messages.",
    ],
    "qber": [
        "Pick channel noise or Eve's interception fraction as the variable on the x-axis.",
        "For every value, BB84 is run many times with different random seeds, so one lucky run cannot mislead.",
        "The mean QBER and its spread (standard deviation) are plotted as points with error bars.",
        "Theory: noise p → QBER p; Eve on fraction f → QBER f/4. Matching points = correct simulation.",
        "Above the red 11% line no secure key can be produced; read off where the curve crosses it.",
    ],
    "b92": [
        "Only two states: |0⟩ means bit 0, |+⟩ means bit 1. They overlap, so they can never be told apart perfectly.",
        "Bob randomly measures in Z (0/1) or X (+/−).",
        "Z gives 1 → it cannot have been |0⟩, so Alice sent |+⟩ (bit 1). X gives − → it cannot have been |+⟩, so Alice "
        "sent |0⟩ (bit 0). All other outcomes are ambiguous and dropped: about 75% of qubits.",
        "A revealed sample gives the QBER, exactly as in BB84. Eve's measurements add errors and change the kept fraction.",
        "The remaining conclusive bits form the key (about half as long as BB84's).",
    ],
    "e91": [
        "A source creates pairs in the entangled state (|00⟩+|11⟩)/√2 and sends one particle to Alice, one to Bob. "
        "Before measurement neither particle has a definite value.",
        "Alice picks 0°, 45° or 90°; Bob picks 45°, 90° or 135°, independently and at random for every pair.",
        "When both chose the same angle (45/45 or 90/90) their results are perfectly correlated: those become key bits.",
        "Four mixed angle pairs are combined into S = E(0,45) − E(0,135) + E(90,45) + E(90,135), where E is the "
        "average agreement (+1 same, −1 opposite).",
        "Any classical (or measured-by-Eve) system gives |S| ≤ 2. Quantum entanglement can reach 2√2 ≈ 2.83. "
        "S > 2 proves the pairs were untouched.",
    ],
    "qrng": [
        "A qubit is prepared in the definite state |0⟩.",
        "The Hadamard gate puts it into an equal superposition: 50% chance of 0, 50% chance of 1.",
        "Measuring it collapses the superposition to 0 or 1 unpredictably: one random bit.",
        "This is repeated for every requested bit (simulated on Qiskit Aer).",
        "Statistical tests check balance, runs, block patterns and entropy. Each gives a p-value; ≥ 0.01 = pass.",
    ],
    "network": [
        "Alice–Relay 1, Relay 1–Relay 2, Relay 2–Bob (and the backup Alice–Relay 3–Bob) each run their own BB84.",
        "Each link checks its own QBER; a link with Eve on it shows ≈ 25% and is rejected.",
        "The main route is tried first; if a relay is down or a link is rejected, the backup route via Relay 3 is used.",
        "Alice XORs her key with link key 1. Relay 1 removes link key 1 (now it sees the key), adds link key 2, and so on.",
        "Bob removes the last link key and gets Alice's key. Every relay on the way has seen it, so they must be trusted.",
    ],
    "message": [
        "The trusted-node network produces a key shared by Hospital A (Alice) and Hospital B (Bob).",
        "If every route has a rejected link, there is no safe key and the report is never sent.",
        "XOR: each bit of the report is combined with a key bit. AES-256-GCM: the key becomes an AES key.",
        "Only the ciphertext crosses the network: without the key it is meaningless.",
        "Bob applies the same key and recovers the original report exactly.",
    ],
    "arena": [
        "Choose Normal (clean), Noisy (more bit flips), Eve (intercept-resend) or a compromised relay link.",
        "BB84, or the relay network for the relay scenario, is run with those settings.",
        "QBER, errors and whether the key was delivered are measured.",
        "Run all scenarios to put every result on one chart next to the normal baseline.",
        "The automatic report gives a SAFE / WARNING / ATTACK verdict, findings and recommendations to download.",
    ],
}


def live_note(key: str, step: int):
    """Numbers from the last run in this tab, attached to the clicked step (if a run exists)."""
    ss = st.session_state
    try:
        if key == "bb84" and "bb84" in ss:
            r = ss["bb84"][0]
            notes = {0: f"Last run: Alice sent {r['n_bits']} qubits.",
                     1: f"Last run: Eve intercepted {r.get('eve_prob', 0):.0%}, noise {r.get('noise', 0):.0%}.",
                     4: f"Last run: {r['sifted_length']} of {r['n_bits']} bits kept ({r['sifted_length'] / max(r['n_bits'], 1):.0%}).",
                     5: f"Last run: {r['errors']} errors in {r['sample_size']} sampled bits → QBER {r['qber']:.1%}.",
                     7: f"Last run: final key length {r['key_length']} bits."}
            return notes.get(step)
        if key == "e91" and "e91" in ss:
            r = ss["e91"][0]
            notes = {2: f"Last run: {r['sifted_length']} key bits from matching angles, QBER {r['qber']:.1%}.",
                     3: f"Last run: S = {r['chsh_S']:.3f}.",
                     4: f"Last run: S = {r['chsh_S']:.3f} → {'entangled (S > 2)' if r['chsh_S'] > 2 else 'NOT entangled (S ≤ 2)'}."}
            return notes.get(step)
        if key == "b92" and "b92" in ss:
            b = ss["b92"][0][0]
            notes = {2: f"Last run: {b['sifted_length']} of {b['n_bits']} qubits were conclusive.",
                     3: f"Last run: QBER {b['qber']:.1%}."}
            return notes.get(step)
        if key == "network" and "net" in ss:
            r = ss["net"][0]
            notes = {1: "Last run: " + ", ".join(f"{l['link']} {l['qber']:.1%}" for a in r["attempts"] for l in a["links"]),
                     2: f"Last run: route used = {' → '.join(r['path']) if r['path'] else 'none (not delivered)'}."}
            return notes.get(step)
    except Exception:
        return None
    return None

KEYS = [("bb84", "bb84"), ("qber", "qber"), ("b92", "b92"), ("e91", "e91"), ("qrng", "qrng"),
        ("trusted", "network"), ("secure message", "message"), ("arena", "arena")]


def key_for(title: str) -> str:
    t = title.lower()
    return next((k for kw, k in KEYS if kw in t), "bb84")


def panel(title: str):
    e = EXPLAIN[key_for(title)]
    k = key_for(title)
    st.markdown(f"""<div class="sec-title">{title}</div><p class="sec-purpose">{e['purpose']}</p>""", unsafe_allow_html=True)
    labels = [f"{i + 1}. {s}" for i, s in enumerate(e["flow"])]
    pick = st.radio("Walk through the protocol: click a step", labels, horizontal=True, key=f"flow_{k}")
    i = labels.index(pick)
    note = live_note(k, i)
    st.markdown(f"""<div class="stepcard"><div class="n">STEP {i + 1} OF {len(labels)} · {e['flow'][i]}</div>
<p>{DETAILS[k][i]}</p>{f'<p class="live">{note}</p>' if note else ''}</div>""", unsafe_allow_html=True)
    with st.expander("What you set · what the simulation does · how to read the result", expanded=False):
        _boxes(e)


def _boxes(e):
    li = lambda xs: "<ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"
    st.markdown(f"""<div class="explain"><div class="col"><h4>What you set</h4>{li(e['you_set'])}</div>
<div class="col"><h4>What the simulation does</h4>{li(e['does'])}</div>
<div class="col"><h4>How to read the result</h4>{li(e['read'])}</div></div>""", unsafe_allow_html=True)


def box(lines, next_step=None):
    body = "".join(f"<p>{x}</p>" for x in lines)
    nxt = f"<p class='next'><b>Next step:</b> {next_step}</p>" if next_step else ""
    st.markdown(f"<div class='interp'><h4>What this result means</h4>{body}{nxt}</div>", unsafe_allow_html=True)


# ---------------- result interpretations ----------------
def bb84(r):
    n, s, q = r["n_bits"], r["sifted_length"], r["qber"]
    lines = [f"Alice sent <b>{n}</b> qubits; their bases matched on <b>{s}</b> ({s / max(n, 1):.0%}), as expected (≈ 50%).",
             f"In the revealed sample of {r['sample_size']} bits, <b>{r['errors']}</b> disagreed → QBER <b>{q:.1%}</b>."]
    if r.get("eve_prob", 0) > 0:
        lines.append(f"Eve intercepted {r['eve_prob']:.0%} of qubits; theory predicts about {0.25 * r['eve_prob']:.0%} extra errors from her.")
    if r.get("noise", 0) > 0:
        lines.append(f"Channel noise of {r['noise']:.0%} adds about {r['noise']:.0%} errors by itself.")
    if q > THRESHOLD:
        lines.append("This is above 11%, so a secret key is impossible: someone (or something) disturbed the qubits.")
        nxt = "Discard the key, do not encrypt anything with it, and check the channel for eavesdropping."
    elif r.get("secure"):
        lines.append(f"Below 11%: error correction removed the remaining errors and privacy amplification produced "
                     f"<b>{r['key_length']}</b> secret key bits, identical for Alice and Bob.")
        nxt = "Use this key, for example in the Secure Message tab."
    else:
        lines.append("Below 11%, but after error correction and privacy amplification no secret bits were left (too few qubits or too much noise).")
        nxt = "Send more qubits or reduce noise."
    box(lines, nxt)


def b92(b, bb):
    box([f"B92 kept <b>{b['sifted_length']}</b> of {b['n_bits']} qubits ({b['sifted_length'] / max(b['n_bits'], 1):.0%}); "
         f"BB84 with the same settings kept <b>{bb['sifted_length']}</b> ({bb['sifted_length'] / max(bb['n_bits'], 1):.0%}).",
         f"B92 QBER <b>{b['qber']:.1%}</b> vs BB84 <b>{bb['qber']:.1%}</b>.",
         "B92 needs only two states (simpler hardware) but throws away about three quarters of the qubits, and the same "
         "noise or attack produces a higher error rate." + (" A kept fraction above 25% is also a sign of interference."
                                                           if b["sifted_length"] / max(b["n_bits"], 1) > 0.29 else "")],
        "Discard the key if QBER is above 11%; otherwise B92 still yields a usable (shorter) key.")


def e91(r):
    S = r["chsh_S"]
    lines = [f"Measured CHSH value <b>S = {S:.2f}</b> (quantum maximum 2.83, classical limit 2.00).",
             f"Matching-angle results gave <b>{r['key_length']}</b> key bits with QBER <b>{r['qber']:.1%}</b>."]
    if S > 2:
        lines.append("S is above 2: the correlations are stronger than any classical system allows, so the pairs are still "
                     "entangled and nobody has measured them." + (" However, QBER is above 11%, so the key is still rejected." if r["qber"] > THRESHOLD else ""))
        nxt = "Accept the key." if r["qber"] <= THRESHOLD else "Discard the key; reduce noise or investigate."
    else:
        lines.append("S is 2 or less: the Bell inequality is not violated, so the entanglement is broken. This is what happens "
                     "when an eavesdropper measures the particles.")
        nxt = "Reject the key and treat the source or channel as compromised."
    box(lines, nxt)


def qrng(good, bad):
    fails = [k for k, v in bad["tests"].items() if not v[1]]
    box([f"Fair quantum generator: <b>{good['ones_fraction']:.1%}</b> ones, "
         f"{'passed all tests' if good['passed'] else 'failed at least one test'}.",
         f"Biased generator: <b>{bad['ones_fraction']:.1%}</b> ones, failed {len(fails)} test(s)"
         + (f" ({', '.join(fails)})." if fails else "."),
         "The tests look for patterns: unequal 0/1 counts, too many or too few runs, predictable blocks. "
         "Passing means no pattern was detected, not that the bits are proven random."],
        "Use only generators that pass; on real hardware, certified QRNGs are needed for keys.")


def qber_study(df, kind):
    agg = df.groupby("setting")["qber"].mean()
    over = agg[agg > THRESHOLD]
    cross = f"{over.index[0]:.0%}" if len(over) else "never in this range"
    var = "channel noise" if kind == "noise" else "Eve's intercept fraction"
    box([f"Each point is the average of {df['run'].nunique()} runs; error bars show run-to-run variation.",
         f"The mean QBER first exceeds 11% at {var} = <b>{cross}</b>.",
         "Noise raises QBER at the same rate as its probability; a full intercept-resend Eve adds about 25%.",
         "Because both look the same in QBER, any error above the threshold must be treated as an attack."],
        "Compare with the theory line; then switch between noise and Eve to see both effects.")


def network(r):
    if r["delivered"]:
        lines = [f"The key reached Bob via <b>{' → '.join(r['path'])}</b>."]
        rej = [l["link"] for a in r["attempts"] for l in a["links"] if not l["accepted"]]
        if rej:
            lines.append(f"Rejected link(s): {', '.join(rej)} (QBER too high or relay down), so the backup route was used.")
        lines.append(f"Relays on the route ({', '.join(r['path'][1:-1]) or 'none'}) saw the key: they must be trusted.")
        nxt = "Use the delivered key; physical security of every relay is still required."
    else:
        lines = ["The key could <b>not</b> reach Bob: " + "; ".join(a["reason"] for a in r["attempts"]) + "."]
        nxt = "Repair the failed relay, enable a backup route, or wait until the attacked link is clean."
    box(lines, nxt)


def message(o):
    net = o["net"]
    if "cipher" not in o:
        box(["The message was <b>not sent</b>: no secure key could be agreed (attack detected or no working route).",
             "This is the security system working: a compromised key is never used."],
            "Remove the attack or enable the backup route, then send again.")
        return
    ok = o.get("plain") == o.get("msg")
    box([f"A {len(net['alice_key'])}-bit key was agreed over {' → '.join(net['path'])}.",
         "Only the ciphertext travelled; without the key it is meaningless.",
         "Bob decrypted it with his copy of the key" + (": the text matches the original exactly." if ok else ".")],
        "Try enabling the attack to see the message being blocked.")


def arena(r):
    q = r["qber"]
    if r.get("leaked_to"):
        box([f"Scenario result: QBER <b>{q:.1%}</b>, which looks normal, but relay <b>{', '.join(r['leaked_to'])}</b> kept a copy of the key.",
             "This is the blind spot of trusted-node networks: QBER only detects someone measuring qubits on a link. "
             "A dishonest relay never disturbs any qubit, so no check fires. Verdict: <b>LEAKED (undetected)</b>."],
            "Compare with “Eve on relay link”: same network, but there the QBER check catches the attacker.")
        return
    verdict = "ATTACK" if q > THRESHOLD else "WARNING" if q > 0.05 else "SAFE"
    box([f"Scenario result: QBER <b>{q:.1%}</b> → <b>{verdict}</b>.",
         {"SAFE": "Errors are at normal channel level; the key is accepted.",
          "WARNING": "Errors are elevated but under 11%: usable after error correction, but investigate the cause.",
          "ATTACK": "Errors are far above normal; the defence (QBER check) rejects the key."}[verdict]],
        "Press “Run all scenarios” to compare against the normal channel, then download the report.")
