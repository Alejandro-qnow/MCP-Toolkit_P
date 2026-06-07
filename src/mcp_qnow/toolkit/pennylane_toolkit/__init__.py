import json

import pennylane as qml

from mcp_qnow.toolkit.utility_toolkit.json_response import err, ok


def create_qnode(gate_sequence_json: str = '[["Hadamard", 0], ["CNOT", 0, 1]]') -> str:
    try:
        gates: list[list] = json.loads(gate_sequence_json)
        dev = qml.device("default.qubit", wires=2)

        @qml.qnode(dev)
        def circuit():
            for gate in gates:
                name = gate[0].lower()
                if name == "hadamard":
                    qml.Hadamard(gate[1])
                elif name == "cnot":
                    qml.CNOT(wires=[gate[1], gate[2]])
                elif name == "paulix":
                    qml.PauliX(gate[1])
                else:
                    raise ValueError(f"Unsupported gate: {gate[0]}")
            return qml.expval(qml.PauliZ(0))

        value = float(circuit())
        return ok({"expectation_pauli_z0": value, "gates": gates, "wires": 2})
    except Exception as exc:
        return err(str(exc))


def compute_gradient(gate_sequence_json: str = '[["RX", 0, 0.5]]') -> str:
    try:
        gates: list[list] = json.loads(gate_sequence_json)
        dev = qml.device("default.qubit", wires=1)

        @qml.qnode(dev)
        def circuit(params):
            for gate in gates:
                if gate[0].upper() == "RX":
                    qml.RX(params[0], wires=gate[1])
            return qml.expval(qml.PauliZ(0))

        params = qml.numpy.array([0.5], requires_grad=True)
        gradient = qml.grad(circuit)(params)
        return ok({"params": params.tolist(), "gradient": gradient.tolist()})
    except Exception as exc:
        return err(str(exc))


def measure_expectation(observable: str = "PauliZ", wire: int = 0) -> str:
    try:
        dev = qml.device("default.qubit", wires=max(wire + 1, 1))

        @qml.qnode(dev)
        def circuit():
            qml.Hadamard(wire)
            obs_map = {
                "PauliX": qml.PauliX(wire),
                "PauliY": qml.PauliY(wire),
                "PauliZ": qml.PauliZ(wire),
            }
            if observable not in obs_map:
                raise ValueError(f"Unsupported observable: {observable}")
            return qml.expval(obs_map[observable])

        return ok({"observable": observable, "wire": wire, "expectation": float(circuit())})
    except Exception as exc:
        return err(str(exc))
