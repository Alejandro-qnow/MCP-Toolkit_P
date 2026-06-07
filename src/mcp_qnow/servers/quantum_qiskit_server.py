from mcp.server.fastmcp import FastMCP

from mcp_qnow.toolkit.qiskit_toolkit.circuits import create_bell_circuit
from mcp_qnow.toolkit.qiskit_toolkit.simulation import (
    simulate_circuit,
    statevector_info,
    transpile_circuit,
    visualize_circuit,
)

mcp = FastMCP(name="Quantum Qiskit Tools", stateless_http=True)


@mcp.tool()
def create_bell_circuit_tool() -> str:
    """Create a standard 2-qubit Bell-state circuit with measurements."""
    import json

    return json.dumps(create_bell_circuit(), ensure_ascii=False)


@mcp.tool()
def simulate_circuit_tool(qasm2: str | None = None, shots: int = 1024) -> str:
    """Simulate a quantum circuit and return measurement counts and probabilities."""
    import json

    return json.dumps(simulate_circuit(qasm2, shots), ensure_ascii=False)


@mcp.tool()
def statevector_info_tool(qasm2: str | None = None) -> str:
    """Compute entropy and purity for the state prepared by a circuit (without measurements)."""
    import json

    return json.dumps(statevector_info(qasm2), ensure_ascii=False)


@mcp.tool()
def visualize_circuit_tool(qasm2: str | None = None) -> str:
    """Return a text representation and instruction list for a circuit."""
    import json

    return json.dumps(visualize_circuit(qasm2), ensure_ascii=False)


@mcp.tool()
def transpile_circuit_tool(qasm2: str | None = None, optimization_level: int = 1) -> str:
    """Transpile a circuit and report depth, size, and basis gates used."""
    import json

    return json.dumps(transpile_circuit(qasm2, optimization_level), ensure_ascii=False)


def run_stdio() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    run_stdio()
