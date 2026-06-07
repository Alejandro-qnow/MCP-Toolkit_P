"""CLI runner for the Qiskit MCP agent (uses shared core_agent factory)."""

import asyncio
import json

from mcp_qnow.agents.core_agent import run_agent_once

TEST_PROMPTS = [
    "Create a Bell circuit, simulate it with 512 shots, and summarize the results.",
]


async def run() -> None:
    for index, prompt in enumerate(TEST_PROMPTS, start=1):
        print(f"\nTest {index}: {prompt}")
        try:
            response = await run_agent_once("qiskit", prompt)
            last = response["messages"][-1]
            content = last.content if hasattr(last, "content") else last
            print(json.dumps({"result": content}, ensure_ascii=False, indent=2))
        except Exception as exc:
            print(f"Error: {exc}")
        print("-" * 40)


def main() -> None:
    asyncio.run(run())


if __name__ == "__main__":
    main()
