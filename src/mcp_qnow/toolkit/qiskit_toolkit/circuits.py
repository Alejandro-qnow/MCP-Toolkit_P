from qiskit import QuantumCircuit
from qiskit.qasm2 import dumps as qasm_dumps
from qiskit.qasm2 import loads as qasm_loads


def create_bell_circuit() -> dict:
    qc = QuantumCircuit(2, 2)
    qc.h(0)
    qc.cx(0, 1)
    qc.measure([0, 1], [0, 1])
    return circuit_summary(qc)


def circuit_summary(qc: QuantumCircuit) -> dict:
    return {
        "num_qubits": qc.num_qubits,
        "num_clbits": qc.num_clbits,
        "depth": qc.depth(),
        "size": qc.size(),
        "qasm2": qasm_dumps(qc),
    }


def parse_qasm2(qasm2: str) -> QuantumCircuit:
    return qasm_loads(qasm2)


def build_circuit_from_qasm(qasm2: str | None = None) -> QuantumCircuit:
    if qasm2:
        return parse_qasm2(qasm2)
    qc = QuantumCircuit(2, 2)
    qc.h(0)
    qc.cx(0, 1)
    qc.measure([0, 1], [0, 1])
    return qc
