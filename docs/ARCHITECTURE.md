# 🏗️ Arquitetura MORA - Diagrama e Fluxos

## Visão Geral do Sistema

```
┌─────────────────────────────────────────────────────────────────────┐
│                        MORA Multi-Agent System                       │
│                    Tuberculosis Surveillance & Analysis              │
└─────────────────────────────────────────────────────────────────────┘

                              USER QUERY
                                  ↓
            ┌─────────────────────────────────────────┐
            │      InterfaceAgent (Orquestrador)      │
            │  Recebe: Pergunta em linguagem natural  │
            │  Traduz:  → SPARQL, → Estruturado       │
            └──────────────┬──────────────────────────┘
                           ↓
           ╔═══════════════════════════════════════════╗
           ║         RAG HYBRID RETRIEVER              ║
           ║  ┌─────────────────────────────────────┐  ║
           ║  │ 1. Vector Store (FAISS/Chroma)      │  ║
           ║  │    - Sentence-Transformers embeddings
           ║  │    - k-NN search                     │  ║
           ║  └──────────────┬──────────────────────┘  ║
           ║                 ├─ Top-K Docs             ║
           ║  ┌──────────────▼──────────────────────┐  ║
           ║  │ 2. SPARQL Semantic Search           │  ║
           ║  │    - OWL-DL queries                 │  ║
           ║  │    - Ontology instances            │  ║
           ║  └──────────────┬──────────────────────┘  ║
           ║                 ├─ Structured Data        ║
           ║  ┌──────────────▼──────────────────────┐  ║
           ║  │ 3. Fusion & Re-ranking              │  ║
           ║  │    - Relevance scoring              │  ║
           ║  │    - Context aggregation            │  ║
           ║  └──────────────┬──────────────────────┘  ║
           ║                 ↓                        ║
           ║        Retrieved + Ranked Docs          ║
           ╚═════════════════┬═════════════════════════╝
                             ↓
            ┌────────────────────────────────┐
            │    DataAgent (Mediador)        │
            │  ▸ Valida integridade          │
            │  ▸ Rastreia proveniência       │
            │  ▸ Garante coerência           │
            └──────────────┬─────────────────┘
                           ↓
            ┌────────────────────────────────────────┐
            │   AnalysisAgent (Especialista)         │
            │                                        │
            │  ┌──────────────────────────────────┐  │
            │  │ DL Reasoner (HermiT/Pellet)     │  │
            │  │  • Classificação automática      │  │
            │  │  • Materialização de inferências │  │
            │  │  • Validação de consistência     │  │
            │  └──────────────────────────────────┘  │
            │                 ↓                      │
            │  ┌──────────────────────────────────┐  │
            │  │ Regras de Negócio (Clínicas)     │  │
            │  │  • TB ativa ∧ Transmissível → ... │  │
            │  │  • MDR-TB ← ResistantTo Drugs     │  │
            │  │  • Regime → Duração esperada      │  │
            │  └──────────────────────────────────┘  │
            │                 ↓                      │
            │  Análise + Alertas + Confiança         │
            └──────────────┬─────────────────────────┘
                           ↓
            ┌────────────────────────────────────────┐
            │  InterfaceAgent (Formatador)           │
            │  ▸ Compila respostas                   │
            │  ▸ Adiciona citações (doc + IRI)       │
            │  ▸ Explica raciocínio                  │
            └──────────────┬─────────────────────────┘
                           ↓
                    GROUNDED RESPONSE
                  (Com evidências e IRIs)
```

## Camadas da Arquitetura

### 1️⃣ **Data Layer** (Ontologia + Documentos)

```
┌─────────────────────────────────────────┐
│        Ontologia MORA (OWL 2 DL)        │
├─────────────────────────────────────────┤
│ Classes (80+)                           │
│  ├─ Patient                             │
│  ├─ Tuberculosis                        │
│  │  ├─ Tuberculosis_Pulmonary           │
│  │  ├─ Tuberculosis_Extrapulmonary      │
│  │  ├─ Tuberculosis_Active              │
│  │  ├─ Tuberculosis_Latent              │
│  │  ├─ MDR-TB                           │
│  │  └─ XDR-TB                           │
│  ├─ Treatment                           │
│  ├─ Symptom                             │
│  ├─ LabExam                             │
│  └─ ... (80+ classes)                   │
├─────────────────────────────────────────┤
│ Propriedades (50+)                      │
│  ├─ hasDiagnosis (ObjectProperty)       │
│  ├─ hasTreatment                        │
│  ├─ manifestsSymptom                    │
│  ├─ resistantTo                         │
│  ├─ treatmentDuration (DataProperty)    │
│  ├─ isTransmissible (DataProperty)      │
│  └─ ... (50+ propriedades)              │
├─────────────────────────────────────────┤
│ Axiomas + Restrições                    │
│  ├─ Hierarquias (rdfs:subClassOf)       │
│  ├─ Equivalências (owl:equivalentClass) │
│  ├─ Disjunções (owl:disjointWith)       │
│  ├─ Quantificadores (∃, ∀)              │
│  └─ Cardinalidades                      │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│     Documentos Clínicos (RAG Corpus)    │
├─────────────────────────────────────────┤
│  ├─ Protocolos de TB (PDF/Markdown)     │
│  ├─ Guidelines de tratamento            │
│  ├─ Casos clínicos de exemplo           │
│  ├─ Artigos científicos                 │
│  └─ Normas epidemiológicas              │
└─────────────────────────────────────────┘
```

### 2️⃣ **RAG Layer** (Recuperação Híbrida)

```
Vector Store (FAISS)              SPARQL Endpoint
    ↓                                  ↓
Query Embedding               RDF Triple Store
    ↓                                  ↓
Top-K Documents          Semantic Matches
    ↓                                  ↓
    └─────────→ Fusion Module ←────────┘
                   ↓
            Re-ranked Results
            (Top-K final)
```

**Fluxo Detalhado:**

1. **Vector Retrieval**
   - Query → Embedding (Sentence-Transformers)
   - FAISS index search (k=5)
   - Documentos por similiaridade semântica

2. **SPARQL Retrieval**
   - Query → Tradução para SPARQL
   - Triple pattern matching
   - Estruturas ontológicas relevantes

3. **Fusion & Re-ranking**
   - Score combinado (vetor + semântico)
   - Deduplicação
   - Ordenação por relevância

### 3️⃣ **Agent Layer** (LangGraph Orchestration)

```
Entry: DataAgent
  ├─ Valida estrutura ontológica
  ├─ Verifica proveniência
  ├─ Emite validações
  └─ State: data_validations[]

      ↓

Node: AnalysisAgent
  ├─ Carrega reasoner DL
  ├─ Classifica entidades
  ├─ Executa regras de negócio
  ├─ Gera alertas
  └─ State: ontology_inferences[], analysis_results{}

      ↓

Node: InterfaceAgent
  ├─ Agrega resultados
  ├─ Formata respostas
  ├─ Adiciona citações (doc + IRI)
  ├─ Explica raciocínio
  └─ State: final_response, citations[]

      ↓

Exit: Resposta Grounded
```

### 4️⃣ **LLM Integration** (Opcional para NLU)

```
┌──────────────────────────────────────┐
│   User Natural Language Query         │
└──────────────┬───────────────────────┘
               ↓
        ┌─────────────────────┐
        │  LLM (OpenAI/Local)  │
        │  System Prompt:      │
        │  "Traduzir para       │
        │   SPARQL..."         │
        └──────────┬───────────┘
                   ↓
          SPARQL Query String
               ↓
        Ontology Querying
```

## Fluxos de Execução

### Fluxo 1: Query Simples
```
User: "Quais pacientes têm TB-MDR?"
  ↓
InterfaceAgent: Traduz → SPARQL
  ↓
RAG: SPARQL search na ontologia
  ↓
Retorna: Lista de pacientes (IRIs)
  ↓
Resposta: "Paciente P001, P003, P005 têm TB-MDR
          [Inferência: DL Classification]"
```

### Fluxo 2: Query com Análise Clínica
```
User: "Qual regime para paciente X com MDR-TB?"
  ↓
DataAgent: Valida paciente X existe
  ↓
AnalysisAgent: 
  - Classifica como MDR-TB (DL)
  - Busca regime recomendado (ontologia)
  - Valida duração (2HRZE/4HR)
  ↓
Resposta: "Regime 2HRZE/4HR por 20 meses
          Fonte: Protocolo TB, Inferência MDR-TB"
```

### Fluxo 3: Query com Alertas
```
User: "Pacientes com TB ativa e sem tratamento?"
  ↓
AnalysisAgent:
  - DL Query: hasDiagnosis(Tuberculosis_Active)
  - Regra: ActiveTB ∧ ¬hasTreatment → ALERT
  ↓
Gera: HIGH alert - "Iniciar tratamento"
  ↓
Resposta: "Paciente P002 [ALERT]
          Diagnóstico: TB Ativa
          Ação: Iniciar regime..."
```

## Componentes Chave

### State Management (TypedDict)
```python
class AgentState:
    user_query: str                      # Input original
    retrieved_documents: List[Dict]      # Docs RAG
    ontology_inferences: List[Dict]      # DL results
    data_validations: List[Dict]         # Validações
    analysis_results: Dict               # Análises
    final_response: str                  # Output
    citations: List[Dict]                # Evidências
    messages: List[BaseMessage]          # Histórico
```

### Message Types
```
HumanMessage  → Query do usuário
SystemMessage → Prompts dos agentes
AIMessage     → Respostas dos agentes
```

## Integração com Entregáveis

| Entregável | Componente MORA |
|-----------|-----------------|
| **Relatório Técnico** | Arquitetura.md + Ontology_mapping.md |
| **Ontologia** | src/ontology/ + data/ontology/Ontologia_MORA.xml |
| **Código** | src/ + demo/ |
| **Demo** | cli_interface.py (5-8 cenários) |
| **Diagnóstico** | logs/ + metrics.py |

---

**Versão**: 1.0  
**Última atualização**: 2024  
**Autor**: MORA Development Team
