"""
OpenAI Agent for MORA Multi-Agent System
Provides specialized LLM capabilities for NLU, semantic translation, and analysis
"""

import json
import logging
from typing import Optional, Dict, Any, List
from datetime import date, datetime
from openai import OpenAI

logger = logging.getLogger(__name__)


class JSONEncoder(json.JSONEncoder):
    """Custom JSON encoder to handle non-serializable objects like date/datetime."""
    
    def default(self, obj):
        if isinstance(obj, (date, datetime)):
            return obj.isoformat()
        return super().default(obj)


class OpenAIAgent:
    """
    Unified OpenAI agent for MORA system.
    Supports multiple specialized roles: NLU, Semantic Translation, Analysis, Synthesis.
    """
    
    def __init__(self, api_key: str, model: str = "gpt-4-turbo"):
        """
        Initialize OpenAI Agent.
        
        Args:
            api_key: OpenAI API key
            model: Model to use (default: gpt-4-turbo)
        """
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.conversation_history = []
        logger.info(f"✓ OpenAI Agent initialized with model: {self.model}")
    
    def _call_llm(self, 
                  system_prompt: str, 
                  user_message: str,
                  temperature: float = 0.7,
                  max_tokens: int = 2000,
                  response_format: Optional[str] = None) -> str:
        """
        Internal method to call OpenAI API.
        
        Args:
            system_prompt: System instructions
            user_message: User message/query
            temperature: Creativity parameter (0-1)
            max_tokens: Maximum tokens in response
            response_format: Response format (json_object, text)
        
        Returns:
            Response text from LLM
        """
        try:
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ]
            
            kwargs = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            }
            
            if response_format == "json_object":
                kwargs["response_format"] = {"type": "json_object"}
            
            response = self.client.chat.completions.create(**kwargs)
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Error calling OpenAI API: {e}")
            raise
    
    # ========================================================================
    # NLU AGENT - Natural Language Understanding
    # ========================================================================
    
    def nlu_analyze_query(self, user_query: str) -> Dict[str, Any]:
        """
        Analyze a natural language query and extract structured information.
        
        Args:
            user_query: User's natural language question
        
        Returns:
            Dictionary with intent, entities, and structured query
        """
        system_prompt = """Você é o NLU Agent (Natural Language Understanding) do sistema MORA.
Sua responsabilidade é analisar perguntas em linguagem natural e extrair informações estruturadas.

Responda SEMPRE em JSON válido com a seguinte estrutura:
{
    "intent": "search|analysis|alert|statistics",
    "query_type": "patient|disease|treatment|symptom|medication|other",
    "entities": [
        {
            "type": "string (PATIENT_ID|DISEASE|TREATMENT|SYMPTOM|MEDICATION|etc)",
            "value": "string",
            "confidence": float (0-1)
        }
    ],
    "structured_query": "descrição estruturada da pergunta",
    "confidence": float (0-1),
    "clarification_needed": boolean,
    "clarification_question": "string ou null"
}"""
        
        user_message = f"""Analise a seguinte pergunta de um profissional de saúde:

"{user_query}"

Extraia a intenção, entidades e estruture a pergunta em JSON."""
        
        try:
            response = self._call_llm(
                system_prompt=system_prompt,
                user_message=user_message,
                temperature=0.3,
                max_tokens=1000,
                response_format="json_object"
            )
            
            result = json.loads(response)
            logger.info(f"[NLU] Query analyzed: intent={result.get('intent')}, type={result.get('query_type')}")
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"[NLU] Failed to parse JSON response: {e}")
            return {
                "intent": "unknown",
                "query_type": "other",
                "entities": [],
                "structured_query": user_query,
                "confidence": 0.0,
                "clarification_needed": True,
                "clarification_question": "Não consegui entender sua pergunta. Pode reformular?"
            }
    
    # ========================================================================
    # SEMANTIC TRANSLATION AGENT
    # ========================================================================
    
    def semantic_translate_query(self, 
                                structured_query: Dict[str, Any],
                                ontology_context: str = "") -> Dict[str, Any]:
        """
        Translate a structured query into semantic/SPARQL queries.
        
        Args:
            structured_query: Output from NLU agent
            ontology_context: Context about available ontology classes/properties
        
        Returns:
            Dictionary with SPARQL query and semantic mappings
        """
        system_prompt = """Você é o Semantic Translation Agent do sistema MORA.
Sua responsabilidade é traduzir perguntas estruturadas em consultas semânticas na ontologia MORA.

Responda SEMPRE em JSON válido com a seguinte estrutura:
{
    "sparql_query": "string (SPARQL query para a ontologia)",
    "ontology_classes": ["string (classes OWL relevantes)"],
    "ontology_properties": ["string (propriedades OWL relevantes)"],
    "filters": [
        {
            "property": "string",
            "operator": "string (=, !=, <, >, contains, etc)",
            "value": "string"
        }
    ],
    "reasoning_required": boolean,
    "explanation": "string (explicação da tradução)"
}"""
        
        user_message = f"""Traduza a seguinte pergunta estruturada em uma consulta semântica SPARQL:

Pergunta Estruturada:
{json.dumps(structured_query, ensure_ascii=False, indent=2, cls=JSONEncoder)}

Contexto da Ontologia MORA:
{ontology_context}

Gere uma SPARQL query que capture a intenção da pergunta."""
        
        try:
            response = self._call_llm(
                system_prompt=system_prompt,
                user_message=user_message,
                temperature=0.2,
                max_tokens=1500,
                response_format="json_object"
            )
            
            result = json.loads(response)
            logger.info(f"[Semantic] Query translated: classes={result.get('ontology_classes')}")
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"[Semantic] Failed to parse JSON response: {e}")
            return {
                "sparql_query": "",
                "ontology_classes": [],
                "ontology_properties": [],
                "filters": [],
                "reasoning_required": False,
                "explanation": "Falha ao traduzir query"
            }
    
    # ========================================================================
    # ANALYSIS AGENT - Ontology Analysis
    # ========================================================================
    
    def ontology_analyze_results(self,
                                 query: str,
                                 results: List[Dict[str, Any]],
                                 ontology_context: str = "") -> Dict[str, Any]:
        """
        Analyze ontology query results and apply reasoning.
        
        Args:
            query: Original query
            results: Results from ontology query
            ontology_context: Context about ontology structure
        
        Returns:
            Dictionary with analysis, inferences, and confidence
        """
        system_prompt = """Você é o Ontology Analysis Agent do sistema MORA.
Sua responsabilidade é analisar resultados de consultas na ontologia e aplicar raciocínio DL.

Responda SEMPRE em JSON válido com a seguinte estrutura:
{
    "direct_results": [{"id": "string", "label": "string", "iri": "string"}],
    "inferences": [
        {
            "type": "string (classification|property_inference|rule_application)",
            "description": "string",
            "axioms_used": ["string"],
            "confidence": float (0-1)
        }
    ],
    "validation": {
        "is_consistent": boolean,
        "issues": ["string"]
    },
    "clinical_significance": "string",
    "confidence": float (0-1)
}"""
        
        user_message = f"""Analise os seguintes resultados de consulta na ontologia MORA:

Query Original: {query}

Resultados Obtidos:
{json.dumps(results, ensure_ascii=False, indent=2, cls=JSONEncoder)}

Contexto da Ontologia:
{ontology_context}

Aplique raciocínio DL e extraia inferências significativas."""
        
        try:
            response = self._call_llm(
                system_prompt=system_prompt,
                user_message=user_message,
                temperature=0.5,
                max_tokens=2000,
                response_format="json_object"
            )
            
            result = json.loads(response)
            logger.info(f"[Analysis] Results analyzed: inferences={len(result.get('inferences', []))}")
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"[Analysis] Failed to parse JSON response: {e}")
            return {
                "direct_results": results,
                "inferences": [],
                "validation": {"is_consistent": True, "issues": []},
                "clinical_significance": "Resultados obtidos da ontologia",
                "confidence": 0.7
            }
    
    # ========================================================================
    # SYNTHESIS AGENT - Response Formatting
    # ========================================================================
    
    def synthesis_format_response(self,
                                 original_query: str,
                                 analysis_results: Dict[str, Any],
                                 citations: List[Dict[str, str]] = None) -> str:
        """
        Format final response for healthcare professionals.
        
        Args:
            original_query: Original user query
            analysis_results: Results from analysis agent
            citations: List of citations with IRIs
        
        Returns:
            Formatted response string
        """
        system_prompt = """Você é o Response Synthesis Agent do sistema MORA.
Sua responsabilidade é formatar respostas para profissionais de saúde de forma clara, concisa e bem fundamentada.

A resposta deve incluir:
1. Resposta principal (clara e direta)
2. Justificativa (regras/axiomas aplicados)
3. Citações (fonte + IRI da ontologia)
4. Nível de confiança
5. Recomendações clínicas (se apropriado)

Use markdown para formatação."""
        
        citations_text = ""
        if citations:
            citations_text = "\n\nCitações:\n" + "\n".join([
                f"- {c.get('label', 'N/A')}: {c.get('iri', 'N/A')}"
                for c in citations
            ])
        
        user_message = f"""Formate uma resposta para a seguinte pergunta:

Pergunta: {original_query}

Resultados da Análise:
{json.dumps(analysis_results, ensure_ascii=False, indent=2, cls=JSONEncoder)}

{citations_text}

Crie uma resposta profissional, bem estruturada e fundamentada."""
        
        try:
            response = self._call_llm(
                system_prompt=system_prompt,
                user_message=user_message,
                temperature=0.7,
                max_tokens=2000
            )
            
            logger.info("[Synthesis] Response formatted successfully")
            return response
            
        except Exception as e:
            logger.error(f"[Synthesis] Error formatting response: {e}")
            return "Erro ao formatar resposta. Por favor, tente novamente."
    
    # ========================================================================
    # UTILITY METHODS
    # ========================================================================
    
    def classify_query_type(self, query: str) -> str:
        """
        Quickly classify a query type.
        
        Args:
            query: User query
        
        Returns:
            Query type string
        """
        system_prompt = "Classifique o tipo de pergunta em UMA palavra: patient|disease|treatment|symptom|medication|other"
        
        try:
            response = self._call_llm(
                system_prompt=system_prompt,
                user_message=f'Pergunta: "{query}"',
                temperature=0.1,
                max_tokens=20
            )
            return response.strip().lower()
        except:
            return "other"
    
    def extract_entities(self, query: str, entity_types: List[str] = None) -> List[Dict[str, str]]:
        """
        Extract named entities from query.
        
        Args:
            query: User query
            entity_types: Types of entities to extract
        
        Returns:
            List of extracted entities
        """
        entity_types = entity_types or ["PATIENT_ID", "DISEASE", "TREATMENT", "SYMPTOM"]
        
        system_prompt = f"""Extraia as seguintes entidades da pergunta:
{', '.join(entity_types)}

Responda em JSON: {{"entities": [{{"type": "string", "value": "string"}}]}}"""
        
        try:
            response = self._call_llm(
                system_prompt=system_prompt,
                user_message=f'Pergunta: "{query}"',
                temperature=0.1,
                max_tokens=500,
                response_format="json_object"
            )
            result = json.loads(response)
            return result.get("entities", [])
        except:
            return []


# Singleton instance
_openai_agent: Optional[OpenAIAgent] = None


def get_openai_agent(api_key: str = None, model: str = None) -> OpenAIAgent:
    """
    Get or create OpenAI Agent instance.
    
    Args:
        api_key: OpenAI API key (uses env var if not provided)
        model: Model name (uses config if not provided)
    
    Returns:
        OpenAIAgent instance
    """
    global _openai_agent
    
    if api_key is None:
        from src.config import OPENAI_API_KEY
        api_key = OPENAI_API_KEY
    
    if model is None:
        from src.config import OPENAI_MODEL
        model = OPENAI_MODEL
    
    if _openai_agent is None:
        _openai_agent = OpenAIAgent(api_key=api_key, model=model)
    
    return _openai_agent
