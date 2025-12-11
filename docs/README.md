# MORA Multi-Agent System
Protótipo multiagente integrado com ontologia OWL 2 DL, RAG híbrido e raciocínio automático para análise de tuberculose.

## 📋 Estrutura do Projeto

```
mora-system/
├── requirements.txt              # Dependências Python
├── .env.example                 # Variáveis de ambiente
├── setup.py                     # Setup do projeto
│
├── src/
│   ├── __init__.py
│   ├── config.py               # Configurações globais
│   ├── logger.py               # Sistema de logging
│   │
│   ├── ontology/
│   │   ├── __init__.py
│   │   ├── loader.py           # Carregador da ontologia MORA
│   │   ├── reasoner.py         # HermiT/Pellet wrapper
│   │   └── sparql_client.py    # Cliente SPARQL
│   │
│   ├── rag/
│   │   ├── __init__.py
│   │   ├── vector_store.py     # FAISS/Chroma
│   │   ├── embeddings.py       # Sentence-Transformers
│   │   ├── retriever.py        # Recuperador híbrido
│   │   └── document_loader.py  # Parser de docs
│   │
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── data_agent.py       # DataAgent
│   │   ├── analysis_agent.py   # AnalysisAgent
│   │   ├── interface_agent.py  # InterfaceAgent
│   │   ├── base_agent.py       # Classe base
│   │   └── graph_orchestrator.py # LangGraph
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py          # Pydantic models
│   │
│   └── utils/
│       ├── __init__.py
│       ├── validators.py       # Validação ontológica
│       ├── formatters.py       # Formatação de respostas
│       └── metrics.py          # Coleta de métricas
│
├── data/
│   ├── ontology/
│   │   └── Ontologia_MORA.xml
│   ├── documents/              # PDFs/Markdown de domínio
│   └── test_data/              # Instâncias de teste
│
├── notebooks/
│   ├── 01_ontology_inspection.ipynb
│   ├── 02_rag_pipeline.ipynb
│   ├── 03_agent_workflow.ipynb
│   └── 04_competency_questions.ipynb
│
├── tests/
│   ├── __init__.py
│   ├── test_ontology.py
│   ├── test_agents.py
│   ├── test_rag.py
│   └── test_integration.py
│
├── demo/
│   ├── cli_interface.py        # Interface CLI
│   ├── scenarios.py            # Cenários de demo
│   └── sample_queries.txt      # Queries de exemplo
│
├── docs/
│   ├── architecture.md         # Diagrama da arquitetura
│   ├── ontology_mapping.md     # Mapeamento de CQs
│   ├── prompts.md              # System prompts dos agentes
│   └── api_reference.md        # Referência de APIs
│
└── README.md
```

## 🚀 Quick Start (Windows)

### 1. Setup
```bash
# Clone ou crie a pasta do projeto
mkdir mora-system && cd mora-system

# Crie ambiente virtual
python -m venv venv
venv\Scripts\activate

# Instale dependências
pip install -r requirements.txt
```

### 2. Configure .env
```bash
# Copie o template
copy .env.example .env

# Configure suas variáveis
OPENAI_API_KEY=seu_key_aqui
ONTOLOGY_PATH=data/ontology/Ontologia_MORA.xml
```

### 3. Execute demo
```bash
python -m demo.cli_interface
```

## 📚 Documentação

- **Arquitetura**: `docs/architecture.md`
- **Ontologia**: `docs/ontology_mapping.md` (CQs mapeadas)
- **Prompts**: `docs/prompts.md` (system prompts dos agentes)
- **API**: `docs/api_reference.md`

## 🧪 Testes

```bash
# Todos os testes
pytest tests/ -v

# Teste específico
pytest tests/test_ontology.py::test_load_ontology -v

# Com cobertura
pytest tests/ --cov=src --cov-report=html
```

## 📊 Componentes Principais

### 1. **Ontology Module** (`src/ontology/`)
- Carrega `Ontologia_MORA.xml`
- Wrapper para HermiT/Pellet (raciocínio DL)
- Cliente SPARQL para consultas semânticas
- Validação de axiomas e consistência

### 2. **RAG Module** (`src/rag/`)
- Vector Store: FAISS (in-memory) ou Chroma (persistente)
- Embeddings: Sentence-Transformers (multilíngue)
- Retriever Híbrido: BM25 + vetor + SPARQL
- Document Loader: PDF, Markdown, HTML

### 3. **Multi-Agent System** (`src/agents/`)
- **DataAgent**: População e proveniência
- **AnalysisAgent**: Classificação, alertas, inferências
- **InterfaceAgent**: Consultas, formatação, citações
- **Orchestrator**: LangGraph para controle de fluxo

## 🔗 Fluxo de Requisição

```
User Query
    ↓
[InterfaceAgent] → Traduz pergunta
    ↓
[RAG Retriever] → Busca documentos + ontologia
    ↓
[AnalysisAgent] → Raciocínio DL + regras
    ↓
[DataAgent] → Valida dados + proveniência
    ↓
[InterfaceAgent] → Formata resposta + citações
    ↓
Resposta Grounded
```

## 📝 Exemplo de Query

```python
from src.agents.graph_orchestrator import create_mora_graph

graph = create_mora_graph()

query = "Quais pacientes com TB ativa não iniciaram tratamento?"
result = graph.invoke({
    "user_query": query,
    "documents": [],  # Preenchido pelo RAG
    "ontology_inferences": []  # Preenchido pelo Analysis
})

print(result["response"])
# → "Paciente X (ID: P001) classificado como TB Ativa Pulmonar,
#    sem tratamento iniciado desde DD/MM/YYYY. Recomendação: iniciar
#    regimen básico. [Fonte: prontuário P001, inferência: Tuberculosis_Active]"
```

## 🎯 Competency Questions (CQs)

Mapeadas para axiomas e consultas SPARQL em `docs/ontology_mapping.md`:

- CQ1: Quais pacientes têm TB-MDR confirmada?
- CQ2: Qual é o regime terapêutico apropriado para TB-XDR?
- CQ3: Pacientes com TB ativa devem ser isolados?
- ...

## 📦 Entregáveis Inclusos

- ✅ Código-fonte completo (src/)
- ✅ Ontologia MORA integrada
- ✅ Notebooks de inspeção e teste
- ✅ Suite de testes automatizados
- ✅ CLI e demo interativa
- ✅ Documentação técnica
- ✅ Relatório/template (docs/)

## 🛠️ Desenvolvimento Local

```bash
# Code formatter
black src/ tests/

# Linting
flake8 src/ --max-line-length=100

# Type checking
mypy src/ --ignore-missing-imports

# Run specific agent test
pytest tests/test_agents.py::test_data_agent -v -s
```

## 🔐 Configuração Avançada

- **HermiT local**: Baixe em http://www.hermit-reasoner.com/
- **SPARQL endpoint**: Configure em `config.py` para servidor externo
- **Embeddings custom**: Fine-tune Sentence-Transformers com dados clínicos
- **Async agents**: Ative em `config.py` para processamento paralelo

## ⚖️ Rubrica do Projeto

| Componente | Peso | Status |
|-----------|------|--------|
| Ontologia + DL | 30% | Implementado |
| Agentes + Orquestração | 25% | LangGraph |
| RAG + Grounding | 25% | Híbrido |
| Experimentos | 10% | Métricas em `utils/metrics.py` |
| Apresentação | 10% | README + CLI + demo |
| **Bônus**: Artigo | +20% | Template em `docs/` |

---

**Desenvolvido para**: MESTRADO - Projeto Integrador
**Tecnologias**: Python 3.9+, OWL 2 DL, LangGraph, FAISS, HermiT
**Licença**: MIT
