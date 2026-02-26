"""Blueprint Tools for Unreal MCP.

Provides tools for creating and manipulating Blueprint assets in Unreal Engine.
"""

import logging
from typing import Any, Dict, List, Optional

from mcp.server.fastmcp import Context, FastMCP

from tools.base import unreal_command

logger = logging.getLogger("UnrealMCP")


def register_blueprint_tools(mcp: FastMCP):
    """Register Blueprint tools with the MCP server."""

    @mcp.tool()
    @unreal_command("create_blueprint")
    def create_blueprint(ctx: Context, name: str, parent_class: str) -> Dict[str, Any]:
        """Create a new Blueprint class."""
        return {"name": name, "parent_class": parent_class}

    @mcp.tool()
    @unreal_command("add_component_to_blueprint")
    def add_component_to_blueprint(
        ctx: Context,
        blueprint_name: str,
        component_type: str,
        component_name: str,
        location: Optional[List[float]] = None,
        rotation: Optional[List[float]] = None,
        scale: Optional[List[float]] = None,
        component_properties: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Add a component to a Blueprint.

        Args:
            blueprint_name: Name of the target Blueprint
            component_type: Type of component to add (use component class name without U prefix)
            component_name: Name for the new component
            location: [X, Y, Z] coordinates for component's position
            rotation: [Pitch, Yaw, Roll] values for component's rotation
            scale: [X, Y, Z] values for component's scale
            component_properties: Additional properties to set on the component
        """
        params: Dict[str, Any] = {
            "blueprint_name": blueprint_name,
            "component_type": component_type,
            "component_name": component_name,
            "location": [float(v) for v in (location or [0.0, 0.0, 0.0])],
            "rotation": [float(v) for v in (rotation or [0.0, 0.0, 0.0])],
            "scale": [float(v) for v in (scale or [1.0, 1.0, 1.0])],
        }
        if component_properties:
            params["component_properties"] = component_properties
        return params

    @mcp.tool()
    @unreal_command("set_static_mesh_properties")
    def set_static_mesh_properties(
        ctx: Context,
        blueprint_name: str,
        component_name: str,
        static_mesh: str = "/Engine/BasicShapes/Cube.Cube",
    ) -> Dict[str, Any]:
        """Set static mesh properties on a StaticMeshComponent.

        Args:
            blueprint_name: Name of the target Blueprint
            component_name: Name of the StaticMeshComponent
            static_mesh: Path to the static mesh asset
        """
        return {
            "blueprint_name": blueprint_name,
            "component_name": component_name,
            "static_mesh": static_mesh,
        }

    @mcp.tool()
    @unreal_command("set_component_property")
    def set_component_property(
        ctx: Context,
        blueprint_name: str,
        component_name: str,
        property_name: str,
        property_value: Any,
    ) -> Dict[str, Any]:
        """Set a property on a component in a Blueprint."""
        return {
            "blueprint_name": blueprint_name,
            "component_name": component_name,
            "property_name": property_name,
            "property_value": property_value,
        }

    @mcp.tool()
    @unreal_command("set_physics_properties")
    def set_physics_properties(
        ctx: Context,
        blueprint_name: str,
        component_name: str,
        simulate_physics: bool = True,
        gravity_enabled: bool = True,
        mass: float = 1.0,
        linear_damping: float = 0.01,
        angular_damping: float = 0.0,
    ) -> Dict[str, Any]:
        """Set physics properties on a component."""
        return {
            "blueprint_name": blueprint_name,
            "component_name": component_name,
            "simulate_physics": simulate_physics,
            "gravity_enabled": gravity_enabled,
            "mass": float(mass),
            "linear_damping": float(linear_damping),
            "angular_damping": float(angular_damping),
        }

    @mcp.tool()
    @unreal_command("compile_blueprint")
    def compile_blueprint(ctx: Context, blueprint_name: str) -> Dict[str, Any]:
        """Compile a Blueprint."""
        return {"blueprint_name": blueprint_name}

    @mcp.tool()
    @unreal_command("set_blueprint_property")
    def set_blueprint_property(
        ctx: Context, blueprint_name: str, property_name: str, property_value: Any
    ) -> Dict[str, Any]:
        """Set a property on a Blueprint class default object.

        Args:
            blueprint_name: Name of the target Blueprint
            property_name: Name of the property to set
            property_value: Value to set the property to
        """
        return {
            "blueprint_name": blueprint_name,
            "property_name": property_name,
            "property_value": property_value,
        }

    logger.info("Blueprint tools registered successfully")
