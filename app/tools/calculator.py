"""
Calculator tool for mathematical operations.

Provides safe evaluation of mathematical expressions
for the agent to perform calculations.
"""

import re
from typing import Dict, Any
from app.tools.base import BaseTool, ToolSchema, ToolParameter
from app.utils.logging import setup_logging

logger = setup_logging(__name__)


class CalculatorTool(BaseTool):
    """
    Tool for evaluating mathematical expressions.
    
    Safely evaluates basic arithmetic operations without
    allowing arbitrary code execution.
    """
    
    @property
    def name(self) -> str:
        return "calculator"
    
    @property
    def description(self) -> str:
        return "Evaluates mathematical expressions. Supports +, -, *, /, **, (), and basic functions."
    
    def get_schema(self) -> ToolSchema:
        """
        Define calculator parameter schema.
        
        Returns:
            Schema with expression parameter
        """
        return ToolSchema(
            name=self.name,
            description=self.description,
            parameters=[
                ToolParameter(
                    name="expression",
                    type="string",
                    description="Mathematical expression to evaluate (e.g., '2 + 2', '10 * 5')",
                    required=True
                )
            ]
        )
    
    def _safe_eval(self, expression: str) -> float:
        """
        Safely evaluate a mathematical expression.
        
        Uses a whitelist approach to prevent code injection,
        only allowing mathematical operators and numbers.
        
        Args:
            expression: Mathematical expression string
            
        Returns:
            Evaluated result as float
            
        Raises:
            ValueError: If expression contains invalid characters
        """
        # Remove whitespace
        expr = expression.replace(" ", "")
        
        # Validate that expression only contains safe characters
        # Allow digits, operators, parentheses, and decimal points
        if not re.match(r'^[0-9+\-*/().\s**]+$', expr):
            raise ValueError("Expression contains invalid characters")
        
        # Use eval with restricted globals/locals for safety
        # Only allow built-in math operations
        allowed_names = {
            "abs": abs,
            "round": round,
            "min": min,
            "max": max,
        }
        
        try:
            result = eval(expr, {"__builtins__": {}}, allowed_names)
            return float(result)
        except Exception as e:
            raise ValueError(f"Failed to evaluate expression: {str(e)}")
    
    def execute(self, expression: str, **kwargs: Any) -> Dict[str, Any]:
        """
        Execute calculator operation.
        
        Args:
            expression: Mathematical expression to evaluate
            **kwargs: Additional unused parameters
            
        Returns:
            Dictionary with result or error
        """
        logger.info(f"Executing calculator with expression: {expression}")
        
        try:
            result = self._safe_eval(expression)
            
            return {
                "ok": True,
                "tool": self.name,
                "result": result,
                "expression": expression,
                "error": None
            }
        except Exception as e:
            logger.error(f"Calculator error: {str(e)}")
            
            return {
                "ok": False,
                "tool": self.name,
                "result": None,
                "expression": expression,
                "error": str(e)
            }
