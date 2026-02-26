"""Project Tools for Unreal MCP.

Provides tools for managing project-wide settings and configuration.
"""

import logging
from typing import Any, Dict

from mcp.server.fastmcp import Context, FastMCP

from tools.base import unreal_command

logger = logging.getLogger("UnrealMCP")


def register_project_tools(mcp: FastMCP):
    """Register project tools with the MCP server."""

    @mcp.tool()
    @unreal_command("create_input_mapping")
    def create_input_mapping(
        ctx: Context, action_name: str, key: str, input_type: str = "Action"
    ) -> Dict[str, Any]:
        """Create an input mapping for the project.

        Args:
            action_name: Name of the input action
            key: Key to bind (SpaceBar, LeftMouseButton, etc.)
            input_type: Type of input mapping (Action or Axis)
        """
        return {"action_name": action_name, "key": key, "input_type": input_type}

    logger.info("Project tools registered successfully")
