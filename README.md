# MORA Multi-Agent System (Refactored)

**Tuberculosis Surveillance & Analysis with LLM-Powered Natural Language Understanding**

## Overview

MORA is a sophisticated multi-agent system designed for tuberculosis surveillance and clinical analysis. The refactored version integrates **OpenAI's LLM agents** for natural language understanding and semantic translation, enabling healthcare professionals to query complex ontological knowledge using natural language.

### Key Features

- **LLM-Powered NLU**: OpenAI GPT-4 for understanding natural language queries
- **Semantic Translation**: Automatic conversion of natural language to SPARQL/ontology queries
- **DL Reasoning**: Description Logic reasoning with HermiT/Pellet
- **Multi-Agent Architecture**: 5 specialized agents working in orchestrated pipeline
- **Clinical Grounding**: Responses backed by ontological evidence and IRIs
- **Production-Ready**: Built with LangGraph, Owlready2, and OpenAI APIs

## Architecture

### Agent Pipeline

```
User Query (Natural Language)
    ↓
[1] NLU Agent (Natural Language Understanding)
    ├─ Analyzes query intent and entities
    ├─ Extracts structured information
    └─ Classifies query type
    ↓
[2] Semantic Translation Agent
    ├─ Maps to ontology classes/properties
    ├─ Generates SPARQL queries
    └─ Identifies reasoning requirements
    ↓
[3] Ontology Analysis Agent
    ├─ Executes queries on MORA ontology
    ├─ Retrieves instances and relationships
    └─ Applies DL reasoning
    ↓
[4] Analysis Agent
    ├─ Applies clinical reasoning
    ├─ Generates inferences
    └─ Validates consistency
    ↓
[5] Synthesis Agent
    ├─ Formats professional response
    ├─ Adds citations (IRIs)
    └─ Explains reasoning
    ↓
Grounded Response (with Evidence)
```

### Component Structure

```
MORA_REFACTORED/
├── src/
│   ├── config.py                 # Configuration & system prompts
│   ├── llm/
│   │   └── openai_agent.py       # OpenAI agent with 4 specialized roles
│   ├── ontology/
│   │   └── loader.py             # Ontology management
│   └── agents/
│       └── mora_orchestrator.py  # Multi-agent orchestration
├── data/
│   └── ontology/
│       └── Ontologia_MORA.rdf    # MORA ontology file
├── demo/
│   ├── cli_interface.py          # Interactive CLI
│   └── example_usage.py          # Usage examples
├── requirements.txt              # Dependencies
└── .env                         # Configuration
```

## 🚀 Instalação e Execução

### Pré-requisitos

- **Python 3.9+** ([Download](https://www.python.org/downloads/))
- **OpenAI API Key** ([Get it here](https://platform.openai.com/api-keys))
- Git (opcional, para clonar o repositório)

### ⚙️ Passo a Passo

#### 1️⃣ **Clonar/Baixar o Projeto**
```bash
# Via Git (recomendado)
git clone https://github.com/seu-usuario/mora-system.git
cd mora-system

# Ou extrair o arquivo .zip
cd mora-system
```

#### 2️⃣ **Criar Ambiente Virtual**
```bash
# Windows (PowerShell)
python -m venv venv
venv\Scripts\Activate.ps1

# Windows (CMD)
python -m venv venv
venv\Scripts\activate.bat

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

#### 3️⃣ **Instalar Dependências**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

#### 4️⃣ **Configurar Variáveis de Ambiente**
```bash
# Copiar arquivo de exemplo
cp .env.example .env  # Linux/Mac
copy .env.example .env  # Windows

# Editar o arquivo .env e adicionar sua OpenAI API Key
# Use seu editor preferido (VSCode, Notepad, etc)
```

**Arquivo `.env` mínimo:**
```env
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxx
OPENAI_MODEL=gpt-4-turbo
ONTOLOGY_PATH=data/ontology/Ontologia_MORA.rdf
```

#### 5️⃣ **Preparar Dados (Opcional)**
```bash
# Se você tiver documentos adicionais para RAG:
mkdir data/documents
# Copie seus documentos para: data/documents/
```

### ▶️ Executar o Projeto

#### Opção 1: **Interface CLI Interativa**
```bash
python -m demo.cli_interface
# ou
python demo/cli_interface.py
```

#### Opção 2: **Interface Web (Beta)**
```bash
python frontend/app.py
# Acesse: http://localhost:5000
```

#### Opção 3: **Exemplo de Uso Programático**
```bash
python demo/example_usage.py
```

### 🔍 Verificar Instalação
```bash
# Verificar se as dependências foram instaladas
pip list | grep -E "langchain|langgraph|openai|owlready"

# Testar importação básica
python -c "from src.agents.mora_orchestrator import MORAOrchestrator; print('✅ Instalação OK!')"
```

### ❌ Troubleshooting

| Erro | Solução |
|------|---------|
| `ModuleNotFoundError: No module named 'src'` | Certifique-se de estar na pasta raiz. Tente: `pip install -e .` |
| `OPENAI_API_KEY not found` | Crie `.env` a partir de `.env.example` e adicione sua chave OpenAI |
| Ontologia não encontrada | Verifique se `data/ontology/Ontologia_MORA.rdf` existe |

## 📖 Uso

### Interface CLI Interativa

```bash
python demo/cli_interface.py
```

**Comandos Disponíveis:**
- `query <pergunta>` - Faça uma pergunta em linguagem natural
- `inspect-onto` - Inspione a estrutura da ontologia
- `test-flow` - Execute consultas de teste
- `help` - Mostrar ajuda
- `exit` - Sair

### Uso Programático (Python)

```python
from src.llm.openai_agent import get_openai_agent
from src.agents.mora_orchestrator import run_mora_query

# Inicializar
openai_agent = get_openai_agent()

# Fazer consulta
result = run_mora_query(
    query="Mostrar pacientes com TB-MDR",
    ontology_path="data/ontology/Ontologia_MORA.rdf",
    openai_agent=openai_agent
)

# Acessar resultados
print(result['response'])
print(f"Confiança: {result['confidence']:.2%}")
print(f"Citações: {result['citations']}")
```

### Executar Exemplos

```bash
python demo/example_usage.py
```

## Agent Details

### 1. NLU Agent (Natural Language Understanding)

**Purpose**: Analyze user queries and extract structured information

**Capabilities**:
- Intent classification (search, analysis, alert, statistics)
- Entity extraction (patients, diseases, treatments, symptoms)
- Query type classification
- Confidence scoring
- Clarification request generation

**Output**:
```json
{
    "intent": "search",
    "query_type": "patient",
    "entities": [
        {"type": "DISEASE", "value": "MDR-TB", "confidence": 0.95}
    ],
    "structured_query": "Find all patients with MDR-TB",
    "confidence": 0.92
}
```

### 2. Semantic Translation Agent

**Purpose**: Convert structured queries to ontology-aware queries

**Capabilities**:
- Class/property mapping
- SPARQL query generation
- Filter and restriction definition
- Reasoning requirement identification

**Output**:
```json
{
    "sparql_query": "SELECT ?patient WHERE { ?patient rdf:type mora:Patient . ?patient mora:hasDiagnosis ?diag . ?diag rdf:type mora:MDR_TB . }",
    "ontology_classes": ["Patient", "MDR_TB"],
    "ontology_properties": ["hasDiagnosis"],
    "reasoning_required": true
}
```

### 3. Ontology Analysis Agent

**Purpose**: Execute queries on MORA ontology

**Capabilities**:
- Instance retrieval
- Relationship traversal
- DL reasoning activation
- Result extraction

**Output**:
```
Found 5 patients with MDR-TB:
- Patient P001
- Patient P003
- Patient P005
```

### 4. Analysis Agent

**Purpose**: Apply clinical reasoning to results

**Capabilities**:
- Inference generation
- Consistency validation
- Clinical significance assessment
- Axiom tracking

**Output**:
```json
{
    "direct_results": [...],
    "inferences": [
        {
            "type": "classification",
            "description": "Patient P001 classified as high-risk",
            "axioms_used": ["MDR_TB ⊆ HighRisk"],
            "confidence": 0.98
        }
    ],
    "validation": {"is_consistent": true, "issues": []},
    "confidence": 0.95
}
```

### 5. Synthesis Agent

**Purpose**: Format professional responses

**Capabilities**:
- Response formatting
- Citation generation
- Reasoning explanation
- Clinical recommendations

**Output**:
```
## Patients with MDR-TB

Based on the MORA ontology, we found 5 patients with MDR-TB:
- Patient P001 (IRI: http://mora.org/Patient/P001)
- Patient P003 (IRI: http://mora.org/Patient/P003)
- Patient P005 (IRI: http://mora.org/Patient/P005)

### Reasoning
This result was obtained by:
1. Querying all Patient instances
2. Filtering for those with hasDiagnosis relationship to MDR_TB class
3. Applying DL reasoning to infer additional classifications

### Confidence: 95%
```

## Configuration

### System Prompts

Each agent has a specialized system prompt in `src/config.py`:

- **NLU_AGENT**: Instructs LLM to analyze queries and extract entities
- **SEMANTIC_AGENT**: Instructs LLM to map to ontology concepts
- **ONTOLOGY_AGENT**: Instructs LLM to apply DL reasoning
- **SYNTHESIS_AGENT**: Instructs LLM to format professional responses

### Environment Variables

```bash
# OpenAI
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4-turbo

# Ontology
ONTOLOGY_PATH=data/ontology/Ontologia_MORA.rdf
REASONER_TYPE=hermit

# RAG
VECTOR_STORE_TYPE=faiss
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# System
LOG_LEVEL=INFO
DEMO_MODE=true
```

## API Reference

### OpenAIAgent

```python
from src.llm.openai_agent import get_openai_agent

agent = get_openai_agent()

# NLU Analysis
nlu_result = agent.nlu_analyze_query("Show patients with TB")

# Semantic Translation
semantic = agent.semantic_translate_query(nlu_result, onto_context)

# Ontology Analysis
analysis = agent.ontology_analyze_results(query, results, onto_context)

# Response Synthesis
response = agent.synthesis_format_response(query, analysis, citations)
```

### MORA Orchestrator

```python
from src.agents.mora_orchestrator import run_mora_query

result = run_mora_query(
    query="Your question here",
    ontology_path="path/to/ontology.rdf",
    openai_agent=agent
)

# Access results
print(result['response'])
print(result['confidence'])
print(result['citations'])
print(result['nlu_analysis'])
print(result['semantic_translation'])
print(result['ontology_results'])
print(result['analysis_results'])
```

## Example Queries

### Patient Queries
- "Show all patients in the system"
- "List patients with active TB"
- "Find patients with MDR-TB"
- "Which patients are on treatment?"

### Disease Queries
- "What are the types of tuberculosis?"
- "Explain the difference between TB and LTBI"
- "What causes drug-resistant TB?"

### Clinical Queries
- "What treatments are available?"
- "What are the symptoms of TB?"
- "How long is TB treatment?"
- "What are the risk factors?"

### Analysis Queries
- "Patients with TB but no treatment"
- "Analyze treatment outcomes"
- "Identify high-risk patients"

## Troubleshooting

### OpenAI API Error
```
Error: OpenAI API key not configured
```
**Solution**: Set `OPENAI_API_KEY` environment variable

### Ontology Not Found
```
Error: Ontology not found at data/ontology/Ontologia_MORA.rdf
```
**Solution**: Ensure ontology file exists in the correct location

### Reasoning Error
```
Error: Both reasoners failed
```
**Solution**: Check ontology consistency; continue with direct analysis

## Performance Considerations

- **LLM Calls**: Each query makes 3-5 LLM calls (NLU, Semantic, Analysis, Synthesis)
- **Timeout**: Default 30 seconds per agent
- **Batch Processing**: Use `map` tool for multiple queries
- **Caching**: Consider caching NLU results for similar queries

## Development

### Adding New Agents

1. Create agent class in `src/agents/`
2. Implement `execute(state: AgentState) -> AgentState`
3. Add to graph in `mora_orchestrator.py`
4. Update system prompt in `config.py`

### Extending LLM Capabilities

1. Add method to `OpenAIAgent` class
2. Define system prompt in `config.py`
3. Use in appropriate agent

## 🤝 Contribuindo

Contribuições são bem-vindas! Veja [CONTRIBUTING.md](CONTRIBUTING.md) para diretrizes sobre como contribuir com o projeto.

## 📜 Licença

Este projeto é licenciado sob a Licença MIT - veja o arquivo [LICENSE](LICENSE) para detalhes.

```
Copyright (c) 2024 MORA Development Team

MIT License - Veja LICENSE para detalhes completos
```

## 💬 Suporte e Dúvidas

Para dúvidas ou problemas:

1. **Documentação**: Consulte os guias em [docs/](docs/)
2. **Exemplos**: Revise exemplos em [demo/example_usage.py](demo/example_usage.py)
3. **Issues**: Abra uma issue no GitHub
4. **Logs**: Verifique `logs/mora.log` para detalhes de erro
5. **Discussions**: Use a aba Discussions para dúvidas gerais

## 📊 Status do Projeto

- ✅ **Core Funcionando**: Sistema multi-agente operacional
- ✅ **Ontologia**: MORA RDF carregando corretamente
- ✅ **LLM Integration**: OpenAI GPT-4 integrado
- 🔄 **Interface Web**: Em desenvolvimento
- 📋 **Testes Automatizados**: Planejado

## 🔗 Links Úteis

- [Documentação Técnica](docs/Documentacao_Tecnica_MORA.md)
- [Questões de Competência](docs/COMPETENCY_QUESTIONS.md)
- [Arquitetura](docs/ARCHITECTURE.md)
- [Guia de Instalação Windows](docs/INSTALL_WINDOWS.md)

---

**Versão**: 2.0.0 (Refatorado com Integração LLM)  
**Última Atualização**: Dezembro 2024  
**Mantido por**: [Seu Nome/Grupo]
