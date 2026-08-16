from backend.agent.tools import TOOL_REGISTRY


def execute_tool(tool_name: str, arguments: dict):

    if tool_name not in TOOL_REGISTRY:
        raise ValueError(
            f"Tool '{tool_name}' is not allowed."
        )

    tool = TOOL_REGISTRY[tool_name]

    return tool(**arguments)
