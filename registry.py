"""
Registry for managing tools from multiple MCP servers
"""

import logging
from typing import Dict, List
from langchain_core.tools import BaseTool
from ..servers.base import BaseMCPServer

logger = logging.getLogger(__name__)


class MCPToolRegistry:
    """Registry for managing tools from multiple MCP servers"""
    
    def __init__(self):
        self.servers: Dict[str, BaseMCPServer] = {}
        self._all_tools: List[BaseTool] = []
        
    async def register_server(self, server: BaseMCPServer) -> None:
        """Register an MCP server and initialize it"""
        await server.initialize()
        self.servers[server.name] = server
        self._refresh_tools()
        logger.info(f"Registered MCP server: {server.name}")
        
    def _refresh_tools(self) -> None:
        """Refresh the aggregated tool list from all servers"""
        self._all_tools = []
        for server in self.servers.values():
            self._all_tools.extend(server.get_tools())
            
    def get_all_tools(self) -> List[BaseTool]:
        """Get all tools from all registered servers"""
        return self._all_tools
        
    def get_server_tools(self, server_name: str) -> List[BaseTool]:
        """Get tools from a specific server"""
        if server_name not in self.servers:
            raise ValueError(f"Server '{server_name}' not found")
        return self.servers[server_name].get_tools()