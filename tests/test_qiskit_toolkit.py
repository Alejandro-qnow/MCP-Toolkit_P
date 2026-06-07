import json

from mcp_qnow.toolkit.qiskit_toolkit.circuits import create_bell_circuit
from mcp_qnow.toolkit.qiskit_toolkit.simulation import (
    simulate_circuit,
    statevector_info,
    transpile_circuit,
    visualize_circuit,
)


def test_create_bell_circuit():
    result = create_bell_circuit()
    assert result["num_qubits"] == 2
    assert result["depth"] >= 1
    assert "OPENQASM" in result["qasm2"]


def test_simulate_circuit_default():
    result = simulate_circuit(shots=256)
    assert sum(result["counts"].values()) == 256
    assert set(result["counts"].keys()).issubset({"00", "11"})


def test_statevector_info():
    result = statevector_info()
    assert result["num_qubits"] == 2
    assert 0 <= result["entropy"] <= 2
    assert 0 <= result["purity"] <= 1


def test_visualize_circuit():
    result = visualize_circuit()
    assert len(result["instructions"]) >= 3
    assert "text_diagram" in result


def test_transpile_circuit():
    result = transpile_circuit(optimization_level=1)
    assert "transpiled" in result
    assert isinstance(result["basis_gates"], list)


def test_simulate_custom_qasm():
    bell = create_bell_circuit()
    result = simulate_circuit(qasm2=bell["qasm2"], shots=128)
    assert sum(result["counts"].values()) == 128
