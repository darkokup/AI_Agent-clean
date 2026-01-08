"""
Tool registry for managing available tools.

Provides centralized access to all tools and
their metadata for the agent and API layer.
"""

from typing import Dict, List, Optional
from app.tools.base import BaseTool
from app.tools.calculator import CalculatorTool
from app.tools.web_search import WebSearchTool
from app.tools.cruise_map import CruiseMapTool
from app.utils.logging import setup_logging

logger = setup_logging(__name__)


class ToolRegistry:
    """
    Registry for managing and accessing agent tools.
    
    Maintains a collection of available tools and provides
    lookup and execution capabilities.
    """
    
    def __init__(self):
        """Initialize tool registry with default tools."""
        self.tools: Dict[str, BaseTool] = {}
        self._register_default_tools()
    
    def _register_default_tools(self) -> None:
        """
        Register default tools (calculator, web_search, cruise_map).
        """
        self.register_tool(CalculatorTool())
        self.register_tool(WebSearchTool())
        self.register_tool(CruiseMapTool())
        
        logger.info(f"Registered {len(self.tools)} default tools")
    
    def register_tool(self, tool: BaseTool) -> None:
        """
        Register a tool in the registry.
        
        Args:
            tool: Tool instance to register
        """
        self.tools[tool.name] = tool
        logger.info(f"Registered tool: {tool.name}")
    
    def get_tool(self, name: str) -> Optional[BaseTool]:
        """
        Get a tool by name.
        
        Args:
            name: Tool name
            
        Returns:
            Tool instance or None if not found
        """
        return self.tools.get(name)
    
    def get_all_tools(self) -> List[BaseTool]:
        """
        Get all registered tools.
        
        Returns:
            List of all tool instances
        """
        return list(self.tools.values())
    
    def get_tool_schemas(self) -> List[Dict]:
        """
        Get schemas for all tools.
        
        Returns:
            List of tool schema dictionaries
        """
        return [tool.get_schema().dict() for tool in self.tools.values()]
    
    def execute_tool(self, name: str, **kwargs) -> Dict:
        """
        Execute a tool by name with parameters.
        
        Args:
            name: Tool name
            **kwargs: Tool parameters
            
        Returns:
            Tool execution result
        """
        tool = self.get_tool(name)
        
        if not tool:
            return {
                "ok": False,
                "tool": name,
                "result": None,
                "error": f"Tool '{name}' not found"
            }
        
        return tool.execute(**kwargs)


# Global tool registry instance
_tool_registry = None


def get_tool_registry() -> ToolRegistry:
    """
    Get the global tool registry instance.
    
    Returns:
        ToolRegistry singleton instance
    """
    global _tool_registry
    if _tool_registry is None:
        _tool_registry = ToolRegistry()
    return _tool_registry
