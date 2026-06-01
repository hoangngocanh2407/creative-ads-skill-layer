"""Minimal MCP server for creative-ads-skill-layer (TIP-001 scaffold).

Model A (Prompt-Recipe server): this server NEVER calls an LLM. For TIP-001
it stands up a stdio MCP server exposing a single ``ping`` health-check prompt
and registers no skill logic yet. Skills (MCP prompts), schemas, resources and
the performance tool arrive in later TIPs.
"""

from mcp.server.fastmcp import FastMCP

from server.registry import register_all

# Server identity. Version is tracked in pyproject.toml (semver).
mcp = FastMCP("creative-ads-skill-layer")


@mcp.prompt()
def ping() -> str:
    """Health-check prompt. Returns a static "server alive" message."""
    return "creative-ads-skill-layer MCP server alive"


# Register all MUST skills (prompts + resources) and the performance tool.
register_all(mcp)


def main() -> None:
    """Run the MCP server over stdio transport."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
