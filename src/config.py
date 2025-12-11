"""
Configuration module for MORA Multi-Agent System (Refactored)
Integração completa com agente LLM OpenAI para NLU e análise semântica
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Fix UTF-8 encoding for Windows console
if sys.platform.startswith('win'):
    import io
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')

load_dotenv()

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
ONTOLOGY_DIR = DATA_DIR / "ontology"
DOCUMENTS_DIR = DATA_DIR / "documents"
TEST_DATA_DIR = DATA_DIR / "test_data"

# Ensure directories exist
for directory in [DATA_DIR, ONTOLOGY_DIR, DOCUMENTS_DIR, TEST_DATA_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Ontology configuration
_ontology_rdf = ONTOLOGY_DIR / "Ontologia_MORA.rdf"
_ontology_xml = ONTOLOGY_DIR / "Ontologia_MORA.xml"
_default_onto = str(_ontology_rdf) if _ontology_rdf.exists() else str(_ontology_xml)
ONTOLOGY_PATH = os.getenv("ONTOLOGY_PATH", _default_onto)
REASONER_TYPE = os.getenv("REASONER_TYPE", "hermit")  # "hermit" or "pellet"
SPARQL_ENDPOINT = os.getenv("SPARQL_ENDPOINT", "http://localhost:3030/mora/sparql")

# ============================================================================
# LLM CONFIGURATION - OPENAI AGENT FOR NLU
# ============================================================================
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")  # "openai", "anthropic", "local"
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4-turbo")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-3-opus")

# Local LLM (Ollama)
LOCAL_LLM_URL = os.getenv("LOCAL_LLM_URL", "http://localhost:11434")
LOCAL_LLM_MODEL = os.getenv("LOCAL_LLM_MODEL", "llama2")

# ============================================================================
# AGENT CONFIGURATION - NEW REFACTORED PIPELINE
# ============================================================================

# NLU Agent (Natural Language Understanding)
SYSTEM_PROMPT_NLU_AGENT = """Você é o NLU Agent (Natural Language Understanding) do sistema MORA.
Sua responsabilidade é:
1. Analisar perguntas em linguagem natural de profissionais de saúde
2. Extrair intenção principal da pergunta
3. Identificar entidades relevantes (pacientes, doenças, tratamentos, etc)
4. Classificar o tipo de consulta (busca, análise, alerta, etc)
5. Estruturar a pergunta em um formato JSON compreensível

Responda SEMPRE em JSON com a seguinte estrutura:
{
    "intent": "string (search|analysis|alert|statistics)",
    "query_type": "string (patient|disease|treatment|symptom|other)",
    "entities": [{"type": "string", "value": "string", "confidence": float}],
    "structured_query": "string (descrição estruturada)",
    "confidence": float (0-1),
    "clarification_needed": boolean,
    "clarification_question": "string (se necessário)"
}"""

# Semantic Translation Agent
SYSTEM_PROMPT_SEMANTIC_AGENT = """Você é o Semantic Translation Agent do sistema MORA.
Sua responsabilidade é:
1. Receber uma pergunta estruturada do NLU Agent
2. Traduzir para consultas semânticas na ontologia MORA
3. Gerar SPARQL queries quando apropriado
4. Mapear conceitos em linguagem natural para classes/propriedades OWL
5. Estruturar filtros e restrições lógicas

Responda SEMPRE em JSON com a seguinte estrutura:
{
    "sparql_query": "string (SPARQL query)",
    "ontology_classes": ["string"],
    "ontology_properties": ["string"],
    "filters": [{"property": "string", "operator": "string", "value": "string"}],
    "reasoning_required": boolean,
    "explanation": "string (explicação da tradução)"
}"""

# Ontology Analysis Agent
SYSTEM_PROMPT_ONTOLOGY_AGENT = """Você é o Ontology Analysis Agent do sistema MORA.
Sua responsabilidade é:
1. Executar consultas na ontologia MORA
2. Aplicar raciocínio DL (Description Logic)
3. Inferir novas informações usando axiomas ontológicos
4. Validar consistência dos resultados
5. Extrair evidências e rastreabilidade

Estruture suas análises com:
- Resultados diretos da ontologia
- Inferências aplicadas
- Axiomas utilizados
- Nível de confiança
- Referências (IRIs)"""

# Response Synthesis Agent
SYSTEM_PROMPT_SYNTHESIS_AGENT = """Você é o Response Synthesis Agent do sistema MORA.
Sua responsabilidade é:
1. Agregar resultados dos agentes anteriores
2. Formatar respostas para profissionais de saúde
3. Adicionar citações com IRIs da ontologia
4. Explicar o raciocínio utilizado
5. Incluir alertas e recomendações quando apropriado

Respostas devem incluir:
- Resposta principal (clara e concisa)
- Justificativa (regras/axiomas aplicados)
- Citações (fonte + IRI da ontologia)
- Nível de confiança
- Recomendações clínicas (se aplicável)"""

# Vector Store Configuration
VECTOR_STORE_TYPE = os.getenv("VECTOR_STORE_TYPE", "faiss")  # "faiss" or "chroma"
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
VECTOR_STORE_PATH = PROJECT_ROOT / "data" / "vector_store"
VECTOR_STORE_PATH.mkdir(parents=True, exist_ok=True)

# RAG Configuration
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "512"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "50"))
K_RETRIEVED_DOCS = int(os.getenv("K_RETRIEVED_DOCS", "5"))
RETRIEVAL_METHOD = os.getenv("RETRIEVAL_METHOD", "hybrid")  # "hybrid", "vector", "bm25", "sparql"

# Agent Configuration
AGENT_TIMEOUT = int(os.getenv("AGENT_TIMEOUT", "30"))
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
ENABLE_ASYNC = os.getenv("ENABLE_ASYNC", "true").lower() == "true"

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = PROJECT_ROOT / "logs" / "mora.log"
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

# Database Configuration (optional for agent state)
DB_TYPE = os.getenv("DB_TYPE", "sqlite")  # "sqlite", "postgresql"
DB_PATH = PROJECT_ROOT / "data" / "mora_state.db"

# Demo Configuration
DEMO_MODE = os.getenv("DEMO_MODE", "true").lower() == "true"
SAMPLE_QUERIES_FILE = PROJECT_ROOT / "demo" / "sample_queries.txt"

# Validation
ENABLE_CONSISTENCY_CHECK = os.getenv("ENABLE_CONSISTENCY_CHECK", "true").lower() == "true"
ENABLE_COMPETENCY_VALIDATION = os.getenv("ENABLE_COMPETENCY_VALIDATION", "true").lower() == "true"

# Reasoner Configuration
REASONER_ENABLED = True
REASONER_INFER_PROPERTIES = True
REASONER_TYPE = "HermiT"  # ou "Pellet"

# Export
__all__ = [
    "PROJECT_ROOT",
    "ONTOLOGY_PATH",
    "REASONER_TYPE",
    "VECTOR_STORE_TYPE",
    "LLM_PROVIDER",
    "OPENAI_API_KEY",
    "OPENAI_MODEL",
    "EMBEDDING_MODEL",
    "CHUNK_SIZE",
    "SYSTEM_PROMPT_NLU_AGENT",
    "SYSTEM_PROMPT_SEMANTIC_AGENT",
    "SYSTEM_PROMPT_ONTOLOGY_AGENT",
    "SYSTEM_PROMPT_SYNTHESIS_AGENT",
]
