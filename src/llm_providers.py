"""
LLM Provider Management System
Supports multiple LLM providers with high context capabilities
"""

import json
import os
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass
from enum import Enum
from dotenv import load_dotenv
load_dotenv()
# Import all provider libraries
from openai import OpenAI

# Google imports
GOOGLE_AVAILABLE = False
genai = None
types = None
try:
    from google import genai
    from google.genai import types
    GOOGLE_AVAILABLE = True
except ImportError:
    pass

# Anthropic imports
ANTHROPIC_AVAILABLE = False
Anthropic = None
try:
    from anthropic import Anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    pass

# Groq imports
GROQ_AVAILABLE = False
Groq = None
try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    pass


class LLMProvider(Enum):
    """Available LLM providers"""
    OPENAI = "openai"
    GOOGLE = "google"
    ANTHROPIC = "anthropic"
    GROQ = "groq"
    OPENROUTER = "openrouter"


@dataclass
class ModelConfig:
    """Configuration for a specific model"""
    name: str
    provider: LLMProvider
    context_length: int
    cost_per_1k_tokens: float
    supports_json: bool
    supports_images: bool
    api_key_env: str
    description: str


class LLMProviderManager:
    """Manages multiple LLM providers and model selection"""
    
    def __init__(self):
        self.models = {
            # OpenAI Models
            "gpt-4o": ModelConfig(
                name="gpt-4o",
                provider=LLMProvider.OPENAI,
                context_length=128000,
                cost_per_1k_tokens=0.015,
                supports_json=True,
                supports_images=True,
                api_key_env="OPENAI_API_KEY",
                description="GPT-4O - Latest OpenAI model with vision"
            ),
            "gpt-4o-mini": ModelConfig(
                name="gpt-4o-mini",
                provider=LLMProvider.OPENAI,
                context_length=128000,
                cost_per_1k_tokens=0.0015,
                supports_json=True,
                supports_images=True,
                api_key_env="OPENAI_API_KEY",
                description="GPT-4O Mini - Cost-effective OpenAI model"
            ),
            
            # Google Models
            "gemini-2.0-flash": ModelConfig(
                name="gemini-2.0-flash",
                provider=LLMProvider.GOOGLE,
                context_length=2000000,  # 2M context
                cost_per_1k_tokens=0.00025,
                supports_json=True,
                supports_images=True,
                api_key_env="GEMINI_API_KEY",
                description="Gemini 2.0 Flash - Ultra-high context, fast inference"
            ),
            "gemini-2.5-pro": ModelConfig(
                name="gemini-2.5-pro",
                provider=LLMProvider.GOOGLE,
                context_length=2000000,  # 2M context
                cost_per_1k_tokens=0.00125,
                supports_json=True,
                supports_images=True,
                api_key_env="GEMINI_API_KEY",
                description="Gemini 2.5 Pro - Ultra-high context, advanced reasoning"
            ),
            
            # Anthropic Models
            "claude-3-5-sonnet-20241022": ModelConfig(
                name="claude-3-5-sonnet-20241022",
                provider=LLMProvider.ANTHROPIC,
                context_length=200000,
                cost_per_1k_tokens=0.015,
                supports_json=True,
                supports_images=True,
                api_key_env="ANTHROPIC_API_KEY",
                description="Claude 3.5 Sonnet - High context, excellent reasoning"
            ),
            
            # Groq Models (fast inference)
            "llama-3.3-70b-versatile": ModelConfig(
                name="llama-3.3-70b-versatile",
                provider=LLMProvider.GROQ,
                context_length=131072,
                cost_per_1k_tokens=0.0008,
                supports_json=True,
                supports_images=False,
                api_key_env="GROQ_API_KEY",
                description="Llama 3.3 70B - Fast inference, high context"
            ),
            "llama-3.1-8b-instant": ModelConfig(
                name="llama-3.1-8b-instant",
                provider=LLMProvider.GROQ,
                context_length=131072,
                cost_per_1k_tokens=0.0001,
                supports_json=True,
                supports_images=False,
                api_key_env="GROQ_API_KEY",
                description="Llama 3.1 8B - Ultra-fast inference, cost-effective"
            ),
            
            # OpenRouter Models (OpenAI-compatible)
            "deepseek/deepseek-chat": ModelConfig(
                name="deepseek/deepseek-chat",
                provider=LLMProvider.OPENROUTER,
                context_length=128000,
                cost_per_1k_tokens=0.00014,
                supports_json=True,
                supports_images=False,
                api_key_env="OPENROUTER_API_KEY",
                description="DeepSeek Chat - Cost-effective, high context"
            ),
            "meta-llama/llama-3.1-405b-instruct": ModelConfig(
                name="meta-llama/llama-3.1-405b-instruct",
                provider=LLMProvider.OPENROUTER,
                context_length=131072,
                cost_per_1k_tokens=0.0054,
                supports_json=True,
                supports_images=False,
                api_key_env="OPENROUTER_API_KEY",
                description="Llama 3.1 405B - Largest open model, excellent performance"
            ),
        }
        
        self.clients = {}
        self.initialize_clients()
    
    def initialize_clients(self):
        """Initialize all available clients"""
        # OpenAI
        if os.getenv("OPENAI_API_KEY"):
            self.clients[LLMProvider.OPENAI] = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        # Google Gemini
        if GOOGLE_AVAILABLE and os.getenv("GEMINI_API_KEY"):
            self.clients[LLMProvider.GOOGLE] = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        
        # Anthropic
        if ANTHROPIC_AVAILABLE and os.getenv("ANTHROPIC_API_KEY"):
            self.clients[LLMProvider.ANTHROPIC] = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        
        # Groq
        if GROQ_AVAILABLE and os.getenv("GROQ_API_KEY"):
            self.clients[LLMProvider.GROQ] = Groq(api_key=os.getenv("GROQ_API_KEY"))
        
        # OpenRouter (OpenAI-compatible)
        if os.getenv("OPENROUTER_API_KEY"):
            self.clients[LLMProvider.OPENROUTER] = OpenAI(
                api_key=os.getenv("OPENROUTER_API_KEY"),
                base_url="https://openrouter.ai/api/v1"
            )
    
    def get_available_models(self, show_all: bool = True) -> Dict[str, ModelConfig]:
        """
        Return all models if show_all is True, otherwise only those with available API keys.
        """
        if show_all:
            return self.models
        else:
            available = {}
            for name, config in self.models.items():
                if os.getenv(config.api_key_env):
                    available[name] = config
            return available

    def check_api_key_for_model(self, model_name: str) -> bool:
        """
        Check if the required API key for the given model is set.
        """
        config = self.models.get(model_name)
        if not config:
            return False
        return bool(os.getenv(config.api_key_env))
    
    def get_high_context_models(self, min_context: int = 200000) -> Dict[str, ModelConfig]:
        """Get models with high context length"""
        available = self.get_available_models()
        return {name: config for name, config in available.items() 
                if config.context_length >= min_context}
    
    def get_best_model_for_task(self, estimated_tokens: int, prefer_cost: bool = False) -> Optional[str]:
        """Select the best model for a given task"""
        available = self.get_available_models()
        
        if not available:
            return None
        
        # Filter models that can handle the token count
        suitable = {name: config for name, config in available.items() 
                   if config.context_length >= estimated_tokens}
        
        if not suitable:
            return None
        
        if prefer_cost:
            # Sort by cost (lowest first)
            return min(suitable.keys(), key=lambda x: suitable[x].cost_per_1k_tokens)
        else:
            # Sort by context length (highest first) for complex tasks
            return max(suitable.keys(), key=lambda x: suitable[x].context_length)
    
    def generate_response(self, model_name: str, system_prompt: str, user_prompt: str, 
                         temperature: float = 0.1, max_tokens: Optional[int] = None) -> str:
        """Generate response using specified model"""
        if model_name not in self.models:
            raise ValueError(f"Model {model_name} not found")
        
        config = self.models[model_name]
        
        if config.provider not in self.clients:
            raise ValueError(f"Provider {config.provider.value} not available (missing API key)")
        
        client = self.clients[config.provider]
        
        try:
            if config.provider == LLMProvider.OPENAI or config.provider == LLMProvider.OPENROUTER or config.provider == LLMProvider.GROQ:
                response = client.chat.completions.create(
                    model=model_name,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=temperature,
                    max_tokens=max_tokens
                )
                return response.choices[0].message.content or ""
            
            elif config.provider == LLMProvider.GOOGLE:
                response = client.models.generate_content(
                    model=model_name,
                    contents=[
                        types.Content(role="user", parts=[types.Part(text=f"{system_prompt}\n\n{user_prompt}")])
                    ],
                    config=types.GenerateContentConfig(
                        temperature=temperature,
                        max_output_tokens=max_tokens
                    )
                )
                return response.text or ""
            
            elif config.provider == LLMProvider.ANTHROPIC:
                response = client.messages.create(
                    model=model_name,
                    max_tokens=max_tokens or 4096,
                    temperature=temperature,
                    system=system_prompt,
                    messages=[
                        {"role": "user", "content": user_prompt}
                    ]
                )
                return response.content[0].text or ""
            
            else:
                raise ValueError(f"Provider {config.provider.value} not implemented")
                
        except Exception as e:
            raise Exception(f"Error generating response with {model_name}: {str(e)}")
    
    def estimate_tokens(self, text: str) -> int:
        """Estimate token count for text"""
        # Rough estimation: 1 token ≈ 4 characters
        return len(text) // 4
    
    def should_use_chunking(self, model_name: str, estimated_tokens: int) -> bool:
        """Determine if chunking is needed for a model"""
        if model_name not in self.models:
            return True
        
        config = self.models[model_name]
        # Use 80% of context length as safety margin
        return estimated_tokens > (config.context_length * 0.8)
    
    def get_model_info(self, model_name: str) -> Dict[str, Any]:
        """Get detailed information about a model"""
        if model_name not in self.models:
            return {}
        
        config = self.models[model_name]
        return {
            "name": config.name,
            "provider": config.provider.value,
            "context_length": config.context_length,
            "cost_per_1k_tokens": config.cost_per_1k_tokens,
            "supports_json": config.supports_json,
            "supports_images": config.supports_images,
            "description": config.description,
            "available": config.provider in self.clients
        }
    
    def get_provider_status(self) -> Dict[str, Dict[str, Any]]:
        """Get status of all providers"""
        status = {}
        for provider in LLMProvider:
            env_key = None
            for config in self.models.values():
                if config.provider == provider:
                    env_key = config.api_key_env
                    break
            
            status[provider.value] = {
                "available": provider in self.clients,
                "api_key_env": env_key,
                "api_key_set": bool(os.getenv(env_key)) if env_key else False,
                "models": [name for name, config in self.models.items() if config.provider == provider]
            }
        
        return status

    def get_llm_client(self, model_name: str):
        """
        Return the client for the provider associated with the given model name.
        """
        config = self.models.get(model_name)
        if not config:
            raise ValueError(f"Model {model_name} not found")
        client = self.clients.get(config.provider)
        if not client:
            raise ValueError(f"Provider {config.provider.value} not available (missing API key)")
        return client