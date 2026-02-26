"""UMG Tools for Unreal MCP.

Provides tools for creating and manipulating UMG Widget Blueprints in Unreal Engine.
"""

import logging
from typing import Any, Dict, List

from mcp.server.fastmcp import Context, FastMCP

from tools.base import unreal_command

logger = logging.getLogger("UnrealMCP")


def register_umg_tools(mcp: FastMCP):
    """Register UMG tools with the MCP server."""

    @mcp.tool()
    @unreal_command("create_umg_widget_blueprint")
    def create_umg_widget_blueprint(
        ctx: Context,
        widget_name: str,
        parent_class: str = "UserWidget",
        path: str = "/Game/UI",
    ) -> Dict[str, Any]:
        """Create a new UMG Widget Blueprint.

        Args:
            widget_name: Name of the widget blueprint to create
            parent_class: Parent class for the widget (default: UserWidget)
            path: Content browser path where the widget should be created
        """
        return {"widget_name": widget_name, "parent_class": parent_class, "path": path}

    @mcp.tool()
    @unreal_command("add_text_block_to_widget")
    def add_text_block_to_widget(
        ctx: Context,
        widget_name: str,
        text_block_name: str,
        text: str = "",
        position: List[float] = [0.0, 0.0],
        size: List[float] = [200.0, 50.0],
        font_size: int = 12,
        color: List[float] = [1.0, 1.0, 1.0, 1.0],
    ) -> Dict[str, Any]:
        """Add a Text Block widget to a UMG Widget Blueprint.

        Args:
            widget_name: Name of the target Widget Blueprint
            text_block_name: Name to give the new Text Block
            text: Initial text content
            position: [X, Y] position in the canvas panel
            size: [Width, Height] of the text block
            font_size: Font size in points
            color: [R, G, B, A] color values (0.0 to 1.0)
        """
        return {
            "widget_name": widget_name,
            "text_block_name": text_block_name,
            "text": text,
            "position": position,
            "size": size,
            "font_size": font_size,
            "color": color,
        }

    @mcp.tool()
    @unreal_command("add_button_to_widget")
    def add_button_to_widget(
        ctx: Context,
        widget_name: str,
        button_name: str,
        text: str = "",
        position: List[float] = [0.0, 0.0],
        size: List[float] = [200.0, 50.0],
        font_size: int = 12,
        color: List[float] = [1.0, 1.0, 1.0, 1.0],
        background_color: List[float] = [0.1, 0.1, 0.1, 1.0],
    ) -> Dict[str, Any]:
        """Add a Button widget to a UMG Widget Blueprint.

        Args:
            widget_name: Name of the target Widget Blueprint
            button_name: Name to give the new Button
            text: Text to display on the button
            position: [X, Y] position in the canvas panel
            size: [Width, Height] of the button
            font_size: Font size for button text
            color: [R, G, B, A] text color values (0.0 to 1.0)
            background_color: [R, G, B, A] button background color values (0.0 to 1.0)
        """
        return {
            "widget_name": widget_name,
            "button_name": button_name,
            "text": text,
            "position": position,
            "size": size,
            "font_size": font_size,
            "color": color,
            "background_color": background_color,
        }

    @mcp.tool()
    @unreal_command("bind_widget_event")
    def bind_widget_event(
        ctx: Context,
        widget_name: str,
        widget_component_name: str,
        event_name: str,
        function_name: str = "",
    ) -> Dict[str, Any]:
        """Bind an event on a widget component to a function.

        Args:
            widget_name: Name of the target Widget Blueprint
            widget_component_name: Name of the widget component (button, etc.)
            event_name: Name of the event to bind (OnClicked, etc.)
            function_name: Name of the function to bind to (auto-generated if empty)
        """
        if not function_name:
            function_name = f"{widget_component_name}_{event_name}"
        return {
            "widget_name": widget_name,
            "widget_component_name": widget_component_name,
            "event_name": event_name,
            "function_name": function_name,
        }

    @mcp.tool()
    @unreal_command("add_widget_to_viewport")
    def add_widget_to_viewport(
        ctx: Context, widget_name: str, z_order: int = 0
    ) -> Dict[str, Any]:
        """Add a Widget Blueprint instance to the viewport.

        Args:
            widget_name: Name of the Widget Blueprint to add
            z_order: Z-order for the widget (higher numbers appear on top)
        """
        return {"widget_name": widget_name, "z_order": z_order}

    @mcp.tool()
    @unreal_command("set_text_block_binding")
    def set_text_block_binding(
        ctx: Context,
        widget_name: str,
        text_block_name: str,
        binding_property: str,
        binding_type: str = "Text",
    ) -> Dict[str, Any]:
        """Set up a property binding for a Text Block widget.

        Args:
            widget_name: Name of the target Widget Blueprint
            text_block_name: Name of the Text Block to bind
            binding_property: Name of the property to bind to
            binding_type: Type of binding (Text, Visibility, etc.)
        """
        return {
            "widget_name": widget_name,
            "text_block_name": text_block_name,
            "binding_property": binding_property,
            "binding_type": binding_type,
        }

    logger.info("UMG tools registered successfully")
