"""Independent check of the NumPy model with real circuits on Qiskit Aer."""
from itertools import product
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qkd.common import save_csv

sim, SHOTS, rows = AerSimulator(), 4000, []
for eve in (False, True):
    err = tot = 0
    for i, (bit, basis, eb) in enumerate(product((0, 1), (0, 1), (0, 1) if eve else (None,))):
        qc = QuantumCircuit(1, 2)
        if bit: qc.x(0)
        if basis: qc.h(0)
        if eve:
            if eb: qc.h(0)
            qc.measure(0, 0)
            if eb: qc.h(0)
        if basis: qc.h(0)          # Bob in the matching (sifted) basis
        qc.measure(0, 1)
        counts = sim.run(qc, shots=SHOTS, seed_simulator=1_000_000*(i+1) + 10_000_000*eve).result().get_counts()
        err += sum(c for k, c in counts.items() if int(k[0]) != bit)
        tot += SHOTS
    rows.append({"eve": eve, "sifted_shots": tot, "qber": err/tot})
    print(rows[-1])
save_csv("results/qiskit_crosscheck.csv", rows)
