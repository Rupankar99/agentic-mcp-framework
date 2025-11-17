"""
Configuration models for MCP servers and agents
"""

from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class MCPServerConfig(BaseModel):
    """Configuration for MCP server"""
    name: str
    endpoint: Optional[str] = None
    api_key: Optional[str] = None
    timeout: int = 30
    metadata: Dict[str, Any] = Field(default_factory=dict)