from mcp.server.fastmcp import FastMCP

from mcp_qnow.toolkit import chemistry_toolkit

mcp = FastMCP(name="Chemistry Tools", stateless_http=True)


@mcp.tool()
def molecular_weight(formula: str) -> str:
    """Calculate molecular weight from a chemical formula (e.g. H2O, C6H12O6)."""
    return chemistry_toolkit.molecular_weight(formula)


@mcp.tool()
def count_atoms(formula: str) -> str:
    """Count atoms per element in a chemical formula."""
    return chemistry_toolkit.count_atoms(formula)


@mcp.tool()
def validate_formula(formula: str) -> str:
    """Validate and parse a chemical formula."""
    return chemistry_toolkit.validate_formula(formula)


def run_stdio() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    run_stdio()
