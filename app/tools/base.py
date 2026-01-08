"""
Base tool interface for agent tools.

Defines the contract that all tools must implement,
enabling the agent to call them consistently.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from pydantic import BaseModel


class ToolParameter(BaseModel):
    """
    Represents a tool parameter definition.
    """
    name: str
    type: str
    description: str
    required: bool = True


class ToolSchema(BaseModel):
    """
    Schema definition for a tool.
    """
    name: str
    description: str
    parameters: list[ToolParameter]


class BaseTool(ABC):
    """
    Abstract base class for all agent tools.
    
    Tools are functions the agent can invoke to perform
    specific operations like calculations or web searches.
    """
    
    @property
    @abstractmethod
    def name(self) -> str:
        """
        Tool name identifier.
        
        Returns:
            Unique name for the tool
        """
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """
        Human-readable description of what the tool does.
        
        Returns:
            Tool description
        """
        pass
    
    @abstractmethod
    def get_schema(self) -> ToolSchema:
        """
        Get the tool's parameter schema.
        
        Returns:
            ToolSchema defining parameters and types
        """
        pass
    
    @abstractmethod
    def execute(self, **kwargs: Any) -> Dict[str, Any]:
        """
        Execute the tool with given parameters.
        
        Args:
            **kwargs: Tool-specific parameters
            
        Returns:
            Dictionary containing the tool's result
        """
        pass
    
    def validate_auth(self, token: Optional[str] = None) -> bool:
        """
        Validate authentication token for tool access.
        
        Args:
            token: Authentication token
            
        Returns:
            True if authorized, False otherwise
        """
        # Default implementation allows all access
        # Override in subclasses for specific auth requirements
        return True
