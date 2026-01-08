"""
Ollama client adapter for LLM inference with streaming support.

Provides HTTP client for communicating with Ollama API,
including retry logic, timeout handling, and streaming responses.
"""

from typing import Iterator, Dict, Any, Optional, List
import json
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential
from app.config import get_settings
from app.utils.logging import setup_logging

logger = setup_logging(__name__)


class OllamaAdapter:
    """
    Adapter for communicating with Ollama API.
    
    Handles both streaming and non-streaming inference requests
    with proper error handling and retry logic.
    """
    
    def __init__(self, model_name: Optional[str] = None):
        """
        Initialize Ollama adapter.
        
        Args:
            model_name: Optional model override (defaults to config)
        """
        settings = get_settings()
        self.base_url = settings.ollama_url
        self.model_name = model_name or settings.ollama_model
        self.timeout = settings.ollama_timeout
        
        logger.info(f"Initialized OllamaAdapter with model: {self.model_name}, base_url: {self.base_url}")
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        stream: bool = False,
        temperature: float = 0.7,
        **kwargs
    ) -> Any:
        """
        Generate completion from Ollama.
        
        Supports both streaming and non-streaming modes with
        automatic retries on failure.
        
        Args:
            prompt: User prompt/query
            system_prompt: Optional system instructions
            stream: Whether to stream the response
            temperature: Sampling temperature (0.0 to 1.0)
            **kwargs: Additional Ollama parameters
            
        Returns:
            Response text (non-streaming) or iterator (streaming)
        """
        url = f"{self.base_url}/api/generate"
        
        logger.info(f"Sending request to Ollama: {url}")
        
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": stream,
            "options": {
                "temperature": temperature,
                **kwargs
            }
        }
        
        # Add system prompt if provided
        if system_prompt:
            payload["system"] = system_prompt
        
        logger.info(f"Sending generate request to Ollama (stream={stream})")
        
        if stream:
            return self._generate_stream(url, payload)
        else:
            return self._generate_sync(url, payload)
    
    def _generate_sync(self, url: str, payload: Dict[str, Any]) -> str:
        """
        Synchronous (non-streaming) generation.
        
        Args:
            url: Ollama API URL
            payload: Request payload
            
        Returns:
            Generated text
        """
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(url, json=payload)
            response.raise_for_status()
            
            result = response.json()
            return result.get("response", "")
    
    def _generate_stream(
        self,
        url: str,
        payload: Dict[str, Any]
    ) -> Iterator[Dict[str, Any]]:
        """
        Streaming generation with chunk-by-chunk yielding.
        
        Args:
            url: Ollama API URL
            payload: Request payload
            
        Yields:
            Dictionaries with response chunks and metadata
        """
        with httpx.Client(timeout=self.timeout) as client:
            with client.stream("POST", url, json=payload) as response:
                response.raise_for_status()
                
                # Process streaming response line by line
                for line in response.iter_lines():
                    if line.strip():
                        try:
                            chunk = json.loads(line)
                            yield chunk
                        except json.JSONDecodeError:
                            logger.warning(f"Failed to decode JSON chunk: {line}")
                            continue
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def chat(
        self,
        messages: List[Dict[str, str]],
        stream: bool = False,
        temperature: float = 0.7,
        **kwargs
    ) -> Any:
        """
        Chat-based completion using message history.
        
        Supports multi-turn conversations with proper message formatting.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            stream: Whether to stream the response
            temperature: Sampling temperature
            **kwargs: Additional Ollama parameters
            
        Returns:
            Response text (non-streaming) or iterator (streaming)
        """
        url = f"{self.base_url}/api/chat"
        
        payload = {
            "model": self.model_name,
            "messages": messages,
            "stream": stream,
            "options": {
                "temperature": temperature,
                **kwargs
            }
        }
        
        logger.info(f"Sending chat request to Ollama (stream={stream})")
        
        if stream:
            return self._chat_stream(url, payload)
        else:
            return self._chat_sync(url, payload)
    
    def _chat_sync(self, url: str, payload: Dict[str, Any]) -> str:
        """
        Synchronous chat completion.
        
        Args:
            url: Ollama API URL
            payload: Request payload
            
        Returns:
            Generated response text
        """
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(url, json=payload)
            response.raise_for_status()
            
            result = response.json()
            message = result.get("message", {})
            return message.get("content", "")
    
    def _chat_stream(
        self,
        url: str,
        payload: Dict[str, Any]
    ) -> Iterator[Dict[str, Any]]:
        """
        Streaming chat completion.
        
        Args:
            url: Ollama API URL
            payload: Request payload
            
        Yields:
            Dictionaries with response chunks and metadata
        """
        with httpx.Client(timeout=self.timeout) as client:
            with client.stream("POST", url, json=payload) as response:
                response.raise_for_status()
                
                for line in response.iter_lines():
                    if line.strip():
                        try:
                            chunk = json.loads(line)
                            yield chunk
                        except json.JSONDecodeError:
                            logger.warning(f"Failed to decode JSON chunk: {line}")
                            continue
    
    def check_health(self) -> bool:
        """
        Check if Ollama service is healthy and reachable.
        
        Returns:
            True if healthy, False otherwise
        """
        try:
            url = f"{self.base_url}/api/tags"
            with httpx.Client(timeout=5.0) as client:
                response = client.get(url)
                response.raise_for_status()
                return True
        except Exception as e:
            logger.error(f"Ollama health check failed: {e}")
            return False
