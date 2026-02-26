"""Unreal Engine TCP connection management."""

import json
import logging
import socket
from typing import Any, Dict, Optional

from config import UNREAL_HOST, UNREAL_PORT, SOCKET_TIMEOUT, BUFFER_SIZE

logger = logging.getLogger("UnrealMCP")


class UnrealConnection:
    """Connection to an Unreal Engine instance.

    Each command opens a fresh TCP connection because UE closes the socket
    after every response.
    """

    def __init__(self, host: str = UNREAL_HOST, port: int = UNREAL_PORT):
        self.host = host
        self.port = port
        self.socket: Optional[socket.socket] = None
        self.connected = False

    # ------------------------------------------------------------------
    # Low-level helpers
    # ------------------------------------------------------------------

    def connect(self) -> bool:
        """Open a TCP connection to Unreal Engine."""
        try:
            if self.socket:
                try:
                    self.socket.close()
                except OSError:
                    pass
                self.socket = None

            logger.info(f"Connecting to Unreal at {self.host}:{self.port}...")
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(SOCKET_TIMEOUT)
            self.socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 65536)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 65536)
            self.socket.connect((self.host, self.port))
            self.connected = True
            logger.info("Connected to Unreal Engine")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Unreal: {e}")
            self.connected = False
            return False

    def disconnect(self) -> None:
        """Close the TCP connection."""
        if self.socket:
            try:
                self.socket.close()
            except OSError:
                pass
        self.socket = None
        self.connected = False

    def _receive_full_response(self) -> bytes:
        """Receive a complete JSON response, handling chunked data."""
        chunks: list[bytes] = []
        self.socket.settimeout(SOCKET_TIMEOUT)
        try:
            while True:
                chunk = self.socket.recv(BUFFER_SIZE)
                if not chunk:
                    if not chunks:
                        raise ConnectionError("Connection closed before receiving data")
                    break
                chunks.append(chunk)
                data = b"".join(chunks)
                try:
                    json.loads(data.decode("utf-8"))
                    logger.info(f"Received complete response ({len(data)} bytes)")
                    return data
                except json.JSONDecodeError:
                    continue
        except socket.timeout:
            if chunks:
                data = b"".join(chunks)
                try:
                    json.loads(data.decode("utf-8"))
                    logger.info(f"Using partial response after timeout ({len(data)} bytes)")
                    return data
                except (json.JSONDecodeError, UnicodeDecodeError):
                    pass
            raise TimeoutError("Timeout receiving Unreal response")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def send_command(self, command: str, params: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """Send a command to Unreal Engine and return the parsed response.

        A fresh TCP connection is created for every call because UE closes
        the socket after each response.
        """
        # Always reconnect (UE closes after each command)
        if self.socket:
            try:
                self.socket.close()
            except OSError:
                pass
            self.socket = None
            self.connected = False

        if not self.connect():
            logger.error("Failed to connect to Unreal Engine for command")
            return None

        try:
            command_obj = {"type": command, "params": params or {}}
            command_json = json.dumps(command_obj)
            logger.info(f"Sending command: {command_json}")
            self.socket.sendall(command_json.encode("utf-8"))

            response_data = self._receive_full_response()
            response = json.loads(response_data.decode("utf-8"))
            logger.info(f"Complete response from Unreal: {response}")

            # Normalise error formats
            if response.get("status") == "error":
                error_message = response.get("error") or response.get("message", "Unknown Unreal error")
                logger.error(f"Unreal error (status=error): {error_message}")
                if "error" not in response:
                    response["error"] = error_message
            elif response.get("success") is False:
                error_message = response.get("error") or response.get("message", "Unknown Unreal error")
                logger.error(f"Unreal error (success=false): {error_message}")
                response = {"status": "error", "error": error_message}

            return response

        except Exception as e:
            logger.error(f"Error sending command: {e}")
            self.connected = False
            return {"status": "error", "error": str(e)}

        finally:
            try:
                if self.socket:
                    self.socket.close()
            except OSError:
                pass
            self.socket = None
            self.connected = False


# ------------------------------------------------------------------
# Singleton accessor
# ------------------------------------------------------------------

_connection: Optional[UnrealConnection] = None


def get_connection() -> Optional[UnrealConnection]:
    """Return the global UnrealConnection singleton (created on first call)."""
    global _connection
    if _connection is None:
        _connection = UnrealConnection()
    return _connection


def reset_connection() -> None:
    """Disconnect and clear the singleton (used during shutdown)."""
    global _connection
    if _connection:
        _connection.disconnect()
        _connection = None
