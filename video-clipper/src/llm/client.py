"""
LLM Client module for interfacing with OpenAI and Google Gemini APIs.
"""
import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class LLMClient:
    """
    Universal LLM client supporting OpenAI and Google Gemini.
    """
    
    def __init__(self, provider: Optional[str] = None, api_key: Optional[str] = None, model: Optional[str] = None):
        """
        Initialize LLM client with specified provider.
        
        Args:
            provider: 'openai' or 'gemini' (defaults to env variable LLM_PROVIDER)
            api_key: API key (defaults to env variable)
            model: Model name (defaults to env variable)
        """
        self.provider = provider or os.getenv('LLM_PROVIDER', 'openai')
        self.api_key = api_key
        self.model = model
        
        if self.provider == 'openai':
            self._init_openai()
        elif self.provider == 'gemini':
            self._init_gemini()
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")
    
    def _init_openai(self):
        """Initialize OpenAI client."""
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError("OpenAI package not installed. Run: pip install openai")
        
        self.api_key = self.api_key or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OpenAI API key not found. Set OPENAI_API_KEY in .env file")
        
        self.client = OpenAI(api_key=self.api_key)
        self.model = self.model or os.getenv('OPENAI_MODEL', 'gpt-4-turbo-preview')
    
    def _init_gemini(self):
        """Initialize Google Gemini client."""
        try:
            import google.generativeai as genai
        except ImportError:
            raise ImportError("Google GenerativeAI package not installed. Run: pip install google-generativeai")
        
        self.api_key = self.api_key or os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("Gemini API key not found. Set GEMINI_API_KEY in .env file")
        
        genai.configure(api_key=self.api_key)
        self.model = self.model or os.getenv('GEMINI_MODEL', 'gemini-pro')
        self.client = genai.GenerativeModel(self.model)
    
    def send_request(self, prompt: str, temperature: float = 0.3, max_tokens: int = 2000) -> str:
        """
        Send request to the LLM and get response.
        
        Args:
            prompt: The prompt to send
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens in response
            
        Returns:
            LLM response text
        """
        if self.provider == 'openai':
            return self._send_openai_request(prompt, temperature, max_tokens)
        elif self.provider == 'gemini':
            return self._send_gemini_request(prompt, temperature, max_tokens)
    
    def _send_openai_request(self, prompt: str, temperature: float, max_tokens: int) -> str:
        """Send request to OpenAI API."""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert video content analyzer."},
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")
    
    def _send_gemini_request(self, prompt: str, temperature: float, max_tokens: int) -> str:
        """Send request to Google Gemini API."""
        try:
            generation_config = {
                'temperature': temperature,
                'max_output_tokens': max_tokens,
            }
            response = self.client.generate_content(
                prompt,
                generation_config=generation_config
            )
            return response.text
        except Exception as e:
            raise Exception(f"Gemini API error: {str(e)}")