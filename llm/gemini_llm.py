"""
Gemini LLM Implementation using google-generativeai
"""

import os
import logging
from typing import Dict, Any, Optional

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

logger = logging.getLogger(__name__)


class GeminiLLM:
    """Gemini LLM client with fallback support"""
    
    def __init__(self, api_key: Optional[str] = None, model_name: str = "gemini-2.0-flash-exp"):
        """
        Initialize Gemini LLM
        
        Args:
            api_key: Gemini API key (falls back to GEMINI_API_KEY env var)
            model_name: Model to use (default: gemini-2.0-flash-exp)
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.model_name = model_name
        self.available = False
        
        if not GEMINI_AVAILABLE:
            logger.warning("google-generativeai not installed. Using MockLLM instead.")
            return
            
        if not self.api_key:
            logger.warning("No Gemini API key found. Using MockLLM instead.")
            return
            
        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(self.model_name)
            self.available = True
            logger.info(f"Gemini LLM initialized with model: {self.model_name}")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini: {e}")
            
    def generate(self, prompt: str, temperature: float = 0.7, max_tokens: int = 2048) -> str:
        """
        Generate text from prompt
        
        Args:
            prompt: Input prompt
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text
        """
        if not self.available:
            raise RuntimeError("Gemini LLM not available")
            
        try:
            generation_config = genai.types.GenerationConfig(
                temperature=temperature,
                max_output_tokens=max_tokens
            )
            
            response = self.model.generate_content(
                prompt,
                generation_config=generation_config
            )
            
            result = response.text
            logger.debug(f"Generated {len(result)} characters")
            return result
            
        except Exception as e:
            logger.error(f"Generation failed: {e}")
            raise
            
    def is_available(self) -> bool:
        """Check if Gemini is available"""
        return self.available
