"""
LLM Client for MORA Multi-Agent System.
Provides unified interface for OpenAI, Anthropic, and local LLMs.
"""

import os
import logging
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)

# Import config
try:
    from src.config import (
        LLM_PROVIDER,
        OPENAI_API_KEY,
        OPENAI_MODEL,
        ANTHROPIC_API_KEY,
        ANTHROPIC_MODEL,
        LOCAL_LLM_URL,
        LOCAL_LLM_MODEL,
        SYSTEM_PROMPT_INTERFACE_AGENT,
    )
except ImportError:
    # Fallback defaults
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4-turbo")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
    ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-3-opus")
    LOCAL_LLM_URL = os.getenv("LOCAL_LLM_URL", "http://localhost:11434")
    LOCAL_LLM_MODEL = os.getenv("LOCAL_LLM_MODEL", "llama2")
    SYSTEM_PROMPT_INTERFACE_AGENT = "Você é um assistente médico especializado em tuberculose."


class LLMClient:
    """
    Unified LLM client that supports multiple providers.
    """
    
    def __init__(self, provider: str = None):
        self.provider = provider or LLM_PROVIDER
        self.client = None
        self.model = None
        self._initialized = False
        
        self._initialize()
    
    def _initialize(self):
        """Initialize the appropriate LLM client based on provider."""
        try:
            if self.provider == "openai":
                self._init_openai()
            elif self.provider == "anthropic":
                self._init_anthropic()
            elif self.provider == "local":
                self._init_local()
            else:
                logger.warning(f"Provider '{self.provider}' não reconhecido, usando modo offline")
                self._initialized = False
        except Exception as e:
            logger.warning(f"Não foi possível inicializar LLM ({self.provider}): {e}")
            self._initialized = False
    
    def _init_openai(self):
        """Initialize OpenAI client."""
        if not OPENAI_API_KEY:
            logger.warning("OPENAI_API_KEY não configurada")
            return
        
        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=OPENAI_API_KEY)
            self.model = OPENAI_MODEL
            self._initialized = True
            logger.info(f"✓ OpenAI client inicializado (model: {self.model})")
        except ImportError:
            logger.warning("openai package não instalado")
        except Exception as e:
            logger.error(f"Erro ao inicializar OpenAI: {e}")
    
    def _init_anthropic(self):
        """Initialize Anthropic client."""
        if not ANTHROPIC_API_KEY:
            logger.warning("ANTHROPIC_API_KEY não configurada")
            return
        
        try:
            from anthropic import Anthropic
            self.client = Anthropic(api_key=ANTHROPIC_API_KEY)
            self.model = ANTHROPIC_MODEL
            self._initialized = True
            logger.info(f"✓ Anthropic client inicializado (model: {self.model})")
        except ImportError:
            logger.warning("anthropic package não instalado")
        except Exception as e:
            logger.error(f"Erro ao inicializar Anthropic: {e}")
    
    def _init_local(self):
        """Initialize local LLM (Ollama) client."""
        try:
            import requests
            # Test connection to Ollama
            response = requests.get(f"{LOCAL_LLM_URL}/api/tags", timeout=2)
            if response.status_code == 200:
                self.client = "ollama"
                self.model = LOCAL_LLM_MODEL
                self._initialized = True
                logger.info(f"✓ Ollama client inicializado (model: {self.model})")
            else:
                logger.warning(f"Ollama não respondeu corretamente: {response.status_code}")
        except Exception as e:
            logger.warning(f"Ollama não disponível em {LOCAL_LLM_URL}: {e}")
    
    @property
    def is_available(self) -> bool:
        """Check if LLM is available."""
        return self._initialized
    
    def generate(self, 
                 prompt: str, 
                 system_prompt: str = None,
                 max_tokens: int = 1000,
                 temperature: float = 0.7) -> Optional[str]:
        """
        Generate a response from the LLM.
        
        Args:
            prompt: User prompt/query
            system_prompt: System instructions
            max_tokens: Maximum tokens in response
            temperature: Creativity parameter (0-1)
        
        Returns:
            Generated text or None if failed
        """
        if not self._initialized:
            return None
        
        system_prompt = system_prompt or SYSTEM_PROMPT_INTERFACE_AGENT
        
        try:
            if self.provider == "openai":
                return self._generate_openai(prompt, system_prompt, max_tokens, temperature)
            elif self.provider == "anthropic":
                return self._generate_anthropic(prompt, system_prompt, max_tokens, temperature)
            elif self.provider == "local":
                return self._generate_local(prompt, system_prompt, max_tokens, temperature)
        except Exception as e:
            logger.error(f"Erro ao gerar resposta LLM: {e}")
            return None
    
    def _generate_openai(self, prompt: str, system_prompt: str, max_tokens: int, temperature: float) -> str:
        """Generate using OpenAI API."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            max_tokens=max_tokens,
            temperature=temperature
        )
        return response.choices[0].message.content
    
    def _generate_anthropic(self, prompt: str, system_prompt: str, max_tokens: int, temperature: float) -> str:
        """Generate using Anthropic API."""
        response = self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            system=system_prompt,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        return response.content[0].text
    
    def _generate_local(self, prompt: str, system_prompt: str, max_tokens: int, temperature: float) -> str:
        """Generate using Ollama API."""
        import requests
        
        response = requests.post(
            f"{LOCAL_LLM_URL}/api/generate",
            json={
                "model": self.model,
                "prompt": f"{system_prompt}\n\nUser: {prompt}\n\nAssistant:",
                "stream": False,
                "options": {
                    "num_predict": max_tokens,
                    "temperature": temperature
                }
            },
            timeout=60
        )
        
        if response.status_code == 200:
            return response.json().get("response", "")
        else:
            raise Exception(f"Ollama error: {response.status_code}")
    
    def classify_query(self, query: str, categories: List[str]) -> Optional[str]:
        """
        Use LLM to classify a query into one of the given categories.
        
        Args:
            query: User query to classify
            categories: List of possible categories
        
        Returns:
            Best matching category or None
        """
        if not self._initialized:
            return None
        
        categories_str = "\n".join([f"- {cat}" for cat in categories])
        
        prompt = f"""Classifique a seguinte pergunta do usuário em UMA das categorias abaixo.
Responda APENAS com o nome exato da categoria, sem explicações.

Categorias disponíveis:
{categories_str}

Pergunta do usuário: "{query}"

Categoria:"""
        
        system_prompt = "Você é um classificador de intenções. Responda apenas com o nome da categoria."
        
        result = self.generate(prompt, system_prompt, max_tokens=50, temperature=0.1)
        
        if result:
            result = result.strip().lower()
            # Find best match
            for cat in categories:
                if cat.lower() in result or result in cat.lower():
                    return cat
        
        return None
    
    def extract_entity(self, query: str, entity_type: str) -> Optional[str]:
        """
        Extract a specific entity from the query.
        
        Args:
            query: User query
            entity_type: Type of entity to extract (e.g., "patient_id", "drug_name")
        
        Returns:
            Extracted entity or None
        """
        if not self._initialized:
            return None
        
        prompt = f"""Extraia o {entity_type} da seguinte pergunta.
Responda APENAS com o valor extraído, sem explicações.
Se não encontrar, responda "NONE".

Pergunta: "{query}"

{entity_type}:"""
        
        system_prompt = "Você é um extrator de entidades. Responda apenas com o valor extraído."
        
        result = self.generate(prompt, system_prompt, max_tokens=50, temperature=0.0)
        
        if result and result.strip().upper() != "NONE":
            return result.strip()
        
        return None


# Singleton instance
_llm_client: Optional[LLMClient] = None


def get_llm(provider: str = None) -> LLMClient:
    """
    Get the LLM client instance (singleton pattern).
    
    Args:
        provider: Override the default provider
    
    Returns:
        LLMClient instance
    """
    global _llm_client
    
    if _llm_client is None or (provider and provider != _llm_client.provider):
        _llm_client = LLMClient(provider)
    
    return _llm_client


def is_llm_available() -> bool:
    """Check if any LLM is available."""
    return get_llm().is_available
