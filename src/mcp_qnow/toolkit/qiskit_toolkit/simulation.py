from qiskit import QuantumCircuit, transpile
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector, entropy, purity
from qiskit.qasm2 import dumps as qasm_dumps

from mcp_qnow.toolkit.qiskit_toolkit.circuits import build_circuit_from_qasm, circuit_summary


def simulate_circuit(qasm2: str | None = None, shots: int = 1024) -> dict:
    qc = build_circuit_from_qasm(qasm2)
    sampler = StatevectorSampler()
    result = sampler.run([qc], shots=shots).result()
    bit_array = result[0].data.c
    counts = bit_array.get_counts()
    total = sum(counts.values())
    probabilities = {state: count / total for state, count in counts.items()}
    return {
        "shots": shots,
        "counts": counts,
        "probabilities": probabilities,
        "qasm2": qasm_dumps(qc),
    }


def statevector_info(qasm2: str | None = None) -> dict:
    qc = build_circuit_from_qasm(qasm2).remove_final_measurements(inplace=False)
    sv = Statevector.from_instruction(qc)
    return {
        "num_qubits": sv.num_qubits,
        "entropy": float(entropy(sv)),
        "purity": float(purity(sv)),
        "dimension": sv.dim,
    }


def visualize_circuit(qasm2: str | None = None) -> dict:
    qc = build_circuit_from_qasm(qasm2)
    instructions = []
    for item in qc.data:
        qubits = ", ".join(str(qc.find_bit(q).index) for q in item.qubits)
        clbits = ", ".join(str(qc.find_bit(c).index) for c in item.clbits)
        instructions.append(
            {
                "name": item.operation.name,
                "qubits": qubits,
                "clbits": clbits,
            }
        )
    return {
        **circuit_summary(qc),
        "instructions": instructions,
        "text_diagram": _text_diagram(qc),
    }


def _text_diagram(qc: QuantumCircuit) -> str:
    lines = [
        f"qubits={qc.num_qubits} clbits={qc.num_clbits} depth={qc.depth()} size={qc.size()}",
    ]
    for item in qc.data:
        qubits = ",".join(str(qc.find_bit(q).index) for q in item.qubits)
        lines.append(f"  {item.operation.name} q[{qubits}]")
    return "\n".join(lines)


def transpile_circuit(qasm2: str | None = None, optimization_level: int = 1) -> dict:
    qc = build_circuit_from_qasm(qasm2)
    transpiled = transpile(qc, optimization_level=optimization_level)
    basis_gates = sorted({inst.operation.name for inst in transpiled.data})
    return {
        "original": circuit_summary(qc),
        "transpiled": circuit_summary(transpiled),
        "optimization_level": optimization_level,
        "basis_gates": basis_gates,
    }
