"""MCP tool common patterns."""

import functools
import logging
from typing import Any, Dict

from connection import get_connection

logger = logging.getLogger("UnrealMCP")


def unreal_command(command_name: str):
    """Decorator that handles the boilerplate for Unreal command tools.

    Automatically:
    - Acquires the Unreal connection
    - Sends the command with the params dict returned by the decorated function
    - Handles errors and logging
    - Returns the response

    The decorated function should build and return a params ``dict``.
    """

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                conn = get_connection()
                if not conn:
                    logger.error("Failed to connect to Unreal Engine")
                    return {"success": False, "message": "Failed to connect to Unreal Engine"}

                params = func(*args, **kwargs)
                response = conn.send_command(command_name, params)

                if not response:
                    logger.error("No response from Unreal Engine")
                    return {"success": False, "message": "No response from Unreal Engine"}

                logger.info(f"{command_name} response: {response}")
                return response
            except Exception as e:
                logger.error(f"Error in {command_name}: {e}")
                return {"success": False, "message": str(e)}

        return wrapper

    return decorator
