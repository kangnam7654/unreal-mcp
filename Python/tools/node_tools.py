"""Blueprint Node Tools for Unreal MCP.

Provides tools for manipulating Blueprint graph nodes and connections.
"""

import logging
from typing import Any, Dict, List, Optional

from mcp.server.fastmcp import Context, FastMCP

from tools.base import unreal_command

logger = logging.getLogger("UnrealMCP")


def register_blueprint_node_tools(mcp: FastMCP):
    """Register Blueprint node manipulation tools with the MCP server."""

    @mcp.tool()
    @unreal_command("add_blueprint_event_node")
    def add_blueprint_event_node(
        ctx: Context,
        blueprint_name: str,
        event_name: str,
        node_position: Optional[List[int]] = None,
    ) -> Dict[str, Any]:
        """Add an event node to a Blueprint's event graph.

        Args:
            blueprint_name: Name of the target Blueprint
            event_name: Name of the event (e.g. 'ReceiveBeginPlay', 'ReceiveTick')
            node_position: Optional [X, Y] position in the graph
        """
        return {
            "blueprint_name": blueprint_name,
            "event_name": event_name,
            "node_position": node_position or [0, 0],
        }

    @mcp.tool()
    @unreal_command("add_blueprint_input_action_node")
    def add_blueprint_input_action_node(
        ctx: Context,
        blueprint_name: str,
        action_name: str,
        node_position: Optional[List[int]] = None,
    ) -> Dict[str, Any]:
        """Add an input action event node to a Blueprint's event graph.

        Args:
            blueprint_name: Name of the target Blueprint
            action_name: Name of the input action to respond to
            node_position: Optional [X, Y] position in the graph
        """
        return {
            "blueprint_name": blueprint_name,
            "action_name": action_name,
            "node_position": node_position or [0, 0],
        }

    @mcp.tool()
    @unreal_command("add_blueprint_function_node")
    def add_blueprint_function_node(
        ctx: Context,
        blueprint_name: str,
        target: str,
        function_name: str,
        params: Optional[Dict[str, Any]] = None,
        node_position: Optional[List[int]] = None,
    ) -> Dict[str, Any]:
        """Add a function call node to a Blueprint's event graph.

        Args:
            blueprint_name: Name of the target Blueprint
            target: Target object for the function (component name or self)
            function_name: Name of the function to call
            params: Optional parameters to set on the function node
            node_position: Optional [X, Y] position in the graph
        """
        return {
            "blueprint_name": blueprint_name,
            "target": target,
            "function_name": function_name,
            "params": params or {},
            "node_position": node_position or [0, 0],
        }

    @mcp.tool()
    @unreal_command("connect_blueprint_nodes")
    def connect_blueprint_nodes(
        ctx: Context,
        blueprint_name: str,
        source_node_id: str,
        source_pin: str,
        target_node_id: str,
        target_pin: str,
    ) -> Dict[str, Any]:
        """Connect two nodes in a Blueprint's event graph.

        Args:
            blueprint_name: Name of the target Blueprint
            source_node_id: ID of the source node
            source_pin: Name of the output pin on the source node
            target_node_id: ID of the target node
            target_pin: Name of the input pin on the target node
        """
        return {
            "blueprint_name": blueprint_name,
            "source_node_id": source_node_id,
            "source_pin": source_pin,
            "target_node_id": target_node_id,
            "target_pin": target_pin,
        }

    @mcp.tool()
    @unreal_command("add_blueprint_variable")
    def add_blueprint_variable(
        ctx: Context,
        blueprint_name: str,
        variable_name: str,
        variable_type: str,
        is_exposed: bool = False,
    ) -> Dict[str, Any]:
        """Add a variable to a Blueprint.

        Args:
            blueprint_name: Name of the target Blueprint
            variable_name: Name of the variable
            variable_type: Type of the variable (Boolean, Integer, Float, Vector, etc.)
            is_exposed: Whether to expose the variable to the editor
        """
        return {
            "blueprint_name": blueprint_name,
            "variable_name": variable_name,
            "variable_type": variable_type,
            "is_exposed": is_exposed,
        }

    @mcp.tool()
    @unreal_command("add_blueprint_get_self_component_reference")
    def add_blueprint_get_self_component_reference(
        ctx: Context,
        blueprint_name: str,
        component_name: str,
        node_position: Optional[List[int]] = None,
    ) -> Dict[str, Any]:
        """Add a node that gets a reference to a component owned by the current Blueprint.

        Args:
            blueprint_name: Name of the target Blueprint
            component_name: Name of the component to get a reference to
            node_position: Optional [X, Y] position in the graph
        """
        return {
            "blueprint_name": blueprint_name,
            "component_name": component_name,
            "node_position": node_position or [0, 0],
        }

    @mcp.tool()
    @unreal_command("add_blueprint_self_reference")
    def add_blueprint_self_reference(
        ctx: Context,
        blueprint_name: str,
        node_position: Optional[List[int]] = None,
    ) -> Dict[str, Any]:
        """Add a 'Get Self' node to a Blueprint's event graph.

        Args:
            blueprint_name: Name of the target Blueprint
            node_position: Optional [X, Y] position in the graph
        """
        return {
            "blueprint_name": blueprint_name,
            "node_position": node_position or [0, 0],
        }

    @mcp.tool()
    @unreal_command("find_blueprint_nodes")
    def find_blueprint_nodes(
        ctx: Context,
        blueprint_name: str,
        node_type: Optional[str] = None,
        event_type: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Find nodes in a Blueprint's event graph.

        Args:
            blueprint_name: Name of the target Blueprint
            node_type: Optional type of node to find (Event, Function, Variable, etc.)
            event_type: Optional specific event type to find (BeginPlay, Tick, etc.)
        """
        return {
            "blueprint_name": blueprint_name,
            "node_type": node_type,
            "event_type": event_type,
        }

    logger.info("Blueprint node tools registered successfully")
