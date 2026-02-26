"""Project configuration. Can be overridden via environment variables."""

import os

UNREAL_HOST = os.getenv("UNREAL_HOST", "127.0.0.1")
UNREAL_PORT = int(os.getenv("UNREAL_PORT", "55557"))
SOCKET_TIMEOUT = int(os.getenv("SOCKET_TIMEOUT", "5"))
BUFFER_SIZE = int(os.getenv("BUFFER_SIZE", "4096"))
LOG_FILE = os.getenv("UNREAL_MCP_LOG", "unreal_mcp.log")
LOG_LEVEL = os.getenv("UNREAL_MCP_LOG_LEVEL", "DEBUG")
WEB_UI_PORT = int(os.getenv("WEB_UI_PORT", "8000"))
