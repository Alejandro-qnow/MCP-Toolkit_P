from mcp.server.fastmcp import FastMCP

from mcp_qnow.toolkit import deepeval_toolkit

mcp = FastMCP(name="DeepEval Tools", stateless_http=True)


@mcp.tool()
def run_answer_relevancy(input_text: str, output_text: str) -> str:
    """Score how relevant an LLM output is to the input using DeepEval."""
    return deepeval_toolkit.run_answer_relevancy(input_text, output_text)


@mcp.tool()
def run_geval(input_text: str, output_text: str, criteria: str) -> str:
    """Run a GEval metric with custom criteria on an input/output pair."""
    return deepeval_toolkit.run_geval(input_text, output_text, criteria)


def run_stdio() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    run_stdio()
