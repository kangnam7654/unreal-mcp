"""Editor Tools for Unreal MCP.

Provides tools for controlling the Unreal Editor viewport,
managing actors, and other editor functionality.
"""

import logging
from typing import Any, Dict, List, Optional

from mcp.server.fastmcp import Context, FastMCP

from connection import get_connection
from tools.base import unreal_command

logger = logging.getLogger("UnrealMCP")


def register_editor_tools(mcp: FastMCP):
    """Register editor tools with the MCP server."""

    @mcp.tool()
    def get_actors_in_level(ctx: Context) -> List[Dict[str, Any]]:
        """Get a list of all actors in the current level."""
        try:
            conn = get_connection()
            if not conn:
                return []
            response = conn.send_command("get_actors_in_level", {})
            if not response:
                return []
            # Handle both response formats
            if "result" in response and "actors" in response["result"]:
                return response["result"]["actors"]
            if "actors" in response:
                return response["actors"]
            logger.warning(f"Unexpected response format: {response}")
            return []
        except Exception as e:
            logger.error(f"Error getting actors: {e}")
            return []

    @mcp.tool()
    def find_actors_by_name(ctx: Context, pattern: str) -> List[str]:
        """Find actors by name pattern."""
        try:
            conn = get_connection()
            if not conn:
                return []
            response = conn.send_command("find_actors_by_name", {"pattern": pattern})
            if not response:
                return []
            return response.get("actors", [])
        except Exception as e:
            logger.error(f"Error finding actors: {e}")
            return []

    @mcp.tool()
    @unreal_command("spawn_actor")
    def spawn_actor(
        ctx: Context,
        name: str,
        type: str,
        location: Optional[List[float]] = None,
        rotation: Optional[List[float]] = None,
    ) -> Dict[str, Any]:
        """Create a new actor in the current level.

        Args:
            ctx: The MCP context
            name: The name to give the new actor (must be unique)
            type: The type of actor to create (e.g. StaticMeshActor, PointLight)
            location: The [x, y, z] world location to spawn at
            rotation: The [pitch, yaw, roll] rotation in degrees
        """
        loc = [float(v) for v in (location or [0.0, 0.0, 0.0])]
        rot = [float(v) for v in (rotation or [0.0, 0.0, 0.0])]
        return {"name": name, "type": type.upper(), "location": loc, "rotation": rot}

    @mcp.tool()
    @unreal_command("delete_actor")
    def delete_actor(ctx: Context, name: str) -> Dict[str, Any]:
        """Delete an actor by name."""
        return {"name": name}

    @mcp.tool()
    @unreal_command("set_actor_transform")
    def set_actor_transform(
        ctx: Context,
        name: str,
        location: Optional[List[float]] = None,
        rotation: Optional[List[float]] = None,
        scale: Optional[List[float]] = None,
    ) -> Dict[str, Any]:
        """Set the transform of an actor."""
        params: Dict[str, Any] = {"name": name}
        if location is not None:
            params["location"] = location
        if rotation is not None:
            params["rotation"] = rotation
        if scale is not None:
            params["scale"] = scale
        return params

    @mcp.tool()
    @unreal_command("get_actor_properties")
    def get_actor_properties(ctx: Context, name: str) -> Dict[str, Any]:
        """Get all properties of an actor."""
        return {"name": name}

    @mcp.tool()
    @unreal_command("set_actor_property")
    def set_actor_property(
        ctx: Context, name: str, property_name: str, property_value: Any
    ) -> Dict[str, Any]:
        """Set a property on an actor."""
        return {"name": name, "property_name": property_name, "property_value": property_value}

    @mcp.tool()
    @unreal_command("spawn_blueprint_actor")
    def spawn_blueprint_actor(
        ctx: Context,
        blueprint_name: str,
        actor_name: str,
        location: Optional[List[float]] = None,
        rotation: Optional[List[float]] = None,
    ) -> Dict[str, Any]:
        """Spawn an actor from a Blueprint.

        Args:
            ctx: The MCP context
            blueprint_name: Name of the Blueprint to spawn from
            actor_name: Name to give the spawned actor
            location: The [x, y, z] world location to spawn at
            rotation: The [pitch, yaw, roll] rotation in degrees
        """
        loc = [float(v) for v in (location or [0.0, 0.0, 0.0])]
        rot = [float(v) for v in (rotation or [0.0, 0.0, 0.0])]
        return {
            "blueprint_name": blueprint_name,
            "actor_name": actor_name,
            "location": loc,
            "rotation": rot,
        }

    logger.info("Editor tools registered successfully")
