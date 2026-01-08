"""
Unit tests for tools.
"""

import pytest
from app.tools.calculator import CalculatorTool
from app.tools.web_search import WebSearchTool
from app.tools.registry import ToolRegistry


def test_calculator_tool():
    """Test calculator tool execution."""
    tool = CalculatorTool()
    
    # Test basic operations
    result = tool.execute(expression="2 + 2")
    assert result["ok"] is True
    assert result["result"] == 4.0
    
    # Test multiplication
    result = tool.execute(expression="10 * 5")
    assert result["ok"] is True
    assert result["result"] == 50.0
    
    # Test complex expression
    result = tool.execute(expression="(10 + 5) * 2")
    assert result["ok"] is True
    assert result["result"] == 30.0


def test_calculator_invalid_expression():
    """Test calculator with invalid expression."""
    tool = CalculatorTool()
    
    # Test invalid characters
    result = tool.execute(expression="import os")
    assert result["ok"] is False
    assert result["error"] is not None


def test_web_search_tool():
    """Test web search tool execution."""
    tool = WebSearchTool()
    
    # Execute search
    result = tool.execute(query="Python programming", num_results=3)
    
    assert result["ok"] is True
    assert "result" in result
    assert "results" in result["result"]
    assert len(result["result"]["results"]) == 3


def test_tool_registry():
    """Test tool registry functionality."""
    registry = ToolRegistry()
    
    # Check default tools are registered
    tools = registry.get_all_tools()
    assert len(tools) >= 2
    
    # Check specific tools
    calc_tool = registry.get_tool("calculator")
    assert calc_tool is not None
    assert calc_tool.name == "calculator"
    
    search_tool = registry.get_tool("web_search")
    assert search_tool is not None
    assert search_tool.name == "web_search"


def test_tool_execution_via_registry():
    """Test executing tools through registry."""
    registry = ToolRegistry()
    
    # Execute calculator
    result = registry.execute_tool("calculator", expression="5 + 3")
    assert result["ok"] is True
    assert result["result"] == 8.0
    
    # Execute non-existent tool
    result = registry.execute_tool("nonexistent", param="value")
    assert result["ok"] is False
    assert "not found" in result["error"]
