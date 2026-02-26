"""Unreal Engine MCP Server.

A simple MCP server for interacting with Unreal Engine.
"""

import logging
import sys
from contextlib import asynccontextmanager
from typing import Any, AsyncIterator, Dict

from mcp.server.fastmcp import FastMCP

from config import LOG_FILE, LOG_LEVEL
from connection import get_connection, reset_connection

# Configure logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.DEBUG),
    format="%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s",
    handlers=[logging.FileHandler(LOG_FILE)],
)
logger = logging.getLogger("UnrealMCP")


# ------------------------------------------------------------------
# Backward-compat shim: old tool files import this function.
# New code should use ``from connection import get_connection``.
# ------------------------------------------------------------------
def get_unreal_connection():
    return get_connection()


# ------------------------------------------------------------------
# Lifespan
# ------------------------------------------------------------------


@asynccontextmanager
async def server_lifespan(server: FastMCP) -> AsyncIterator[Dict[str, Any]]:
    """Handle server startup and shutdown."""
    logger.info("UnrealMCP server starting up")
    try:
        conn = get_connection()
        if conn:
            logger.info("Connected to Unreal Engine on startup")
        else:
            logger.warning("Could not connect to Unreal Engine on startup")
    except Exception as e:
        logger.error(f"Error connecting to Unreal Engine on startup: {e}")

    try:
        yield {}
    finally:
        reset_connection()
        logger.info("Unreal MCP server shut down")


# ------------------------------------------------------------------
# MCP Server
# ------------------------------------------------------------------

mcp = FastMCP(
    "UnrealMCP",
    description="Unreal Engine integration via Model Context Protocol",
    lifespan=server_lifespan,
)

# Register tools
from tools.editor_tools import register_editor_tools
from tools.blueprint_tools import register_blueprint_tools
from tools.node_tools import register_blueprint_node_tools
from tools.project_tools import register_project_tools
from tools.umg_tools import register_umg_tools

register_editor_tools(mcp)
register_blueprint_tools(mcp)
register_blueprint_node_tools(mcp)
register_project_tools(mcp)
register_umg_tools(mcp)


@mcp.prompt()
def info():
    """Information about available Unreal MCP tools and best practices."""
    return """
    # Unreal MCP Server Tools and Best Practices

    ## UMG (Widget Blueprint) Tools
    - `create_umg_widget_blueprint(widget_name, parent_class, path)` - Create a new UMG Widget Blueprint
    - `add_text_block_to_widget(widget_name, text_block_name, ...)` - Add a Text Block widget
    - `add_button_to_widget(widget_name, button_name, ...)` - Add a Button widget
    - `bind_widget_event(widget_name, widget_component_name, event_name, function_name)` - Bind events
    - `add_widget_to_viewport(widget_name, z_order)` - Add widget to viewport
    - `set_text_block_binding(widget_name, text_block_name, binding_property, binding_type)` - Set bindings

    ## Editor Tools
    - `get_actors_in_level()` - List all actors in current level
    - `find_actors_by_name(pattern)` - Find actors by name pattern
    - `spawn_actor(name, type, location, rotation)` - Create actors
    - `delete_actor(name)` - Remove actors
    - `set_actor_transform(name, location, rotation, scale)` - Modify actor transform
    - `get_actor_properties(name)` - Get actor properties
    - `set_actor_property(name, property_name, property_value)` - Set actor property
    - `spawn_blueprint_actor(blueprint_name, actor_name, location, rotation)` - Spawn Blueprint actors

    ## Blueprint Management
    - `create_blueprint(name, parent_class)` - Create new Blueprint classes
    - `add_component_to_blueprint(blueprint_name, component_type, component_name, ...)` - Add components
    - `set_static_mesh_properties(blueprint_name, component_name, static_mesh)` - Configure meshes
    - `set_component_property(blueprint_name, component_name, property_name, property_value)` - Set component props
    - `set_physics_properties(blueprint_name, component_name, ...)` - Configure physics
    - `compile_blueprint(blueprint_name)` - Compile Blueprint changes
    - `set_blueprint_property(blueprint_name, property_name, property_value)` - Set properties

    ## Blueprint Node Management
    - `add_blueprint_event_node(blueprint_name, event_name, node_position)` - Add event nodes
    - `add_blueprint_input_action_node(blueprint_name, action_name, node_position)` - Add input nodes
    - `add_blueprint_function_node(blueprint_name, target, function_name, params, node_position)` - Add function nodes
    - `connect_blueprint_nodes(blueprint_name, source_node_id, source_pin, target_node_id, target_pin)` - Connect nodes
    - `add_blueprint_variable(blueprint_name, variable_name, variable_type, is_exposed)` - Add variables
    - `add_blueprint_get_self_component_reference(blueprint_name, component_name, node_position)` - Component refs
    - `add_blueprint_self_reference(blueprint_name, node_position)` - Self references
    - `find_blueprint_nodes(blueprint_name, node_type, event_type)` - Find nodes

    ## Project Tools
    - `create_input_mapping(action_name, key, input_type)` - Create input mappings

    ## Best Practices
    - Compile Blueprints after changes
    - Use unique, descriptive names for actors and components
    - Validate transforms and parameters before applying
    - Test functionality in isolation
    """


# ------------------------------------------------------------------
# Entry point
# ------------------------------------------------------------------

if __name__ == "__main__":
    logger.info("Starting MCP server with stdio transport")
    mcp.run(transport="stdio")
