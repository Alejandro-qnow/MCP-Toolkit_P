from mcp.server.fastmcp import FastMCP

from mcp_qnow.toolkit import pennylane_toolkit

mcp = FastMCP(name="Quantum PennyLane Tools", stateless_http=True)


@mcp.tool()
def create_qnode(gate_sequence_json: str = '[["Hadamard", 0], ["CNOT", 0, 1]]') -> str:
    """Build and execute a small PennyLane QNode from a JSON gate sequence."""
    return pennylane_toolkit.create_qnode(gate_sequence_json)


@mcp.tool()
def compute_gradient(gate_sequence_json: str = '[["RX", 0, 0.5]]') -> str:
    """Compute gradients of a parameterized PennyLane QNode."""
    return pennylane_toolkit.compute_gradient(gate_sequence_json)


@mcp.tool()
def measure_expectation(observable: str = "PauliZ", wire: int = 0) -> str:
    """Measure the expectation value of a Pauli observable on a wire."""
    return pennylane_toolkit.measure_expectation(observable, wire)


def run_stdio() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    run_stdio()
