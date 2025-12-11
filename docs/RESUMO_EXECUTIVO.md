# Resumo Executivo - MORA Refatorado

## Visão Geral

O projeto MORA foi completamente refatorado para integrar um **agente de LLM do OpenAI** como componente central do sistema. A nova arquitetura permite que profissionais de saúde façam perguntas em linguagem natural sobre tuberculose e recebam respostas precisas, fundamentadas em uma ontologia OWL complexa, com raciocínio de lógica descritiva.

## Problema Resolvido

**Problema Original**: O sistema anterior não utilizava adequadamente o agente LLM para análise de perguntas em linguagem natural. Faltava um pipeline claro que traduzisse perguntas naturais para consultas ontológicas estruturadas.

**Solução Implementada**: Uma arquitetura de 5 agentes especializados que trabalham em sequência:

1. **NLU Agent** → Entende a pergunta do usuário
2. **Semantic Translation Agent** → Traduz para SPARQL/ontologia
3. **Ontology Analysis Agent** → Executa consultas na ontologia
4. **Analysis Agent** → Aplica raciocínio clínico
5. **Synthesis Agent** → Formata resposta profissional

## Arquitetura Refatorada

```
Pergunta Natural
    ↓
[NLU] Análise de Intenção e Entidades
    ↓
[Semantic] Tradução para SPARQL
    ↓
[Ontology] Execução na Base de Conhecimento
    ↓
[Analysis] Raciocínio Clínico e Inferências
    ↓
[Synthesis] Formatação de Resposta Profissional
    ↓
Resposta Grounded com Evidências
```

## Componentes Principais

### 1. OpenAI Agent (`src/llm/openai_agent.py`)

Classe centralizada que encapsula todas as capacidades do LLM, com métodos especializados:

- `nlu_analyze_query()` - Análise de linguagem natural
- `semantic_translate_query()` - Tradução semântica
- `ontology_analyze_results()` - Análise de resultados
- `synthesis_format_response()` - Síntese de resposta

### 2. Orquestrador de Agentes (`src/agents/mora_orchestrator.py`)

Implementa 5 agentes especializados usando LangGraph:

- `NLUAgent` - Extrai intenção e entidades
- `SemanticTranslationAgent` - Mapeia para ontologia
- `OntologyAnalysisAgent` - Executa queries
- `AnalysisAgent` - Aplica raciocínio
- `SynthesisAgent` - Formata resposta

### 3. Carregador de Ontologia (`src/ontology/loader.py`)

Gerencia a ontologia MORA com:

- Carregamento de arquivo RDF/OWL
- Ativação de reasoners (HermiT/Pellet)
- Consultas a instâncias e propriedades
- Extração de contexto para LLM

### 4. Interface CLI (`demo/cli_interface.py`)

Interface interativa com comandos:

- `query <pergunta>` - Fazer pergunta
- `inspect-onto` - Inspecionar ontologia
- `test-flow` - Testar sistema
- `help` - Ajuda

## Fluxo de Execução Completo

### Exemplo: "Quais pacientes têm TB ativa e não estão em tratamento?"

**Passo 1 - NLU Analysis**
```json
{
  "intent": "alert",
  "query_type": "patient",
  "entities": ["TB ativa", "sem tratamento"],
  "confidence": 0.95
}
```

**Passo 2 - Semantic Translation**
```sparql
SELECT ?patient WHERE {
  ?patient rdf:type mora:Patient .
  ?patient mora:hasDiagnosis mora:Tuberculosis_Active .
  FILTER NOT EXISTS { ?patient mora:hasTreatment ?treatment . }
}
```

**Passo 3 - Ontology Query**
```
Resultados: [Patient_P007, Patient_P012]
```

**Passo 4 - Clinical Analysis**
```json
{
  "inferences": [
    "Pacientes sem tratamento = risco epidemiológico",
    "TB ativa + sem tratamento = caso prioritário"
  ],
  "confidence": 0.99
}
```

**Passo 5 - Formatted Response**
```markdown
## Alerta: Pacientes com TB Ativa sem Tratamento

Identificados 2 pacientes que requerem ação imediata:
- Paciente P007 (IRI: http://mora.org/Patient/P007)
- Paciente P012 (IRI: http://mora.org/Patient/P012)

Recomendação: Iniciar tratamento imediatamente.
Confiança: 99%
```

## Capacidades do Sistema

### Consultas Suportadas

| Tipo | Exemplos |
| :--- | :--- |
| **Pacientes** | Todos os pacientes, pacientes com TB ativa, pacientes em tratamento |
| **Doenças** | Tipos de TB, TB resistente, TB latente, TB extrapulmonar |
| **Tratamentos** | Medicamentos disponíveis, regimes de tratamento, duração |
| **Sintomas** | Sintomas de TB, sintomas respiratórios, manifestações clínicas |
| **Análise** | Pacientes de alto risco, casos prioritários, efetividade de tratamento |

### Saídas Geradas

- **Resposta Principal**: Resposta direta à pergunta do usuário
- **Justificativa**: Explicação do raciocínio utilizado
- **Citações**: IRIs da ontologia para rastreabilidade
- **Confiança**: Score de confiança (0-100%)
- **Recomendações**: Ações clínicas sugeridas (quando apropriado)

## Integração com OpenAI

### Modelos Suportados

- `gpt-4-turbo` (padrão) - Melhor qualidade e raciocínio
- `gpt-4` - Alternativa mais rápida
- Qualquer modelo OpenAI via API

### Prompts do Sistema

Cada agente tem um prompt de sistema especializado que define seu comportamento:

- **NLU**: "Você é o NLU Agent... Responda em JSON com intenção, entidades..."
- **Semantic**: "Você é o Semantic Agent... Gere SPARQL query..."
- **Analysis**: "Você é o Analysis Agent... Aplique raciocínio DL..."
- **Synthesis**: "Você é o Synthesis Agent... Formate resposta profissional..."

## Como Usar

### Instalação Rápida

```bash
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Configurar API
export OPENAI_API_KEY="sk-..."

# 3. Executar CLI
python demo/cli_interface.py
```

### Uso Programático

```python
from src.llm.openai_agent import get_openai_agent
from src.agents.mora_orchestrator import run_mora_query

# Inicializar
agent = get_openai_agent()

# Fazer pergunta
result = run_mora_query(
    query="Pacientes com MDR-TB",
    ontology_path="data/ontology/Ontologia_MORA.rdf",
    openai_agent=agent
)

# Acessar resultados
print(result['response'])
print(f"Confiança: {result['confidence']:.2%}")
print(f"Citações: {result['citations']}")
```

## Estrutura de Arquivos

```
MORA_REFACTORED/
├── src/
│   ├── config.py                 # Configuração e prompts
│   ├── llm/
│   │   ├── __init__.py
│   │   └── openai_agent.py       # Agente OpenAI (4 roles)
│   ├── ontology/
│   │   ├── __init__.py
│   │   └── loader.py             # Gerenciador de ontologia
│   └── agents/
│       ├── __init__.py
│       └── mora_orchestrator.py  # Orquestração (5 agentes)
├── data/
│   └── ontology/
│       └── Ontologia_MORA.rdf    # Arquivo da ontologia
├── demo/
│   ├── cli_interface.py          # Interface CLI
│   └── example_usage.py          # Exemplos de uso
├── docs/
│   ├── Documentacao_Tecnica_MORA.md  # Documentação completa
│   └── RESUMO_EXECUTIVO.md           # Este arquivo
├── requirements.txt              # Dependências Python
├── .env                         # Configuração de ambiente
└── README.md                    # README principal
```

## Tecnologias Utilizadas

| Componente | Tecnologia |
| :--- | :--- |
| **LLM** | OpenAI GPT-4 Turbo |
| **Orquestração** | LangGraph |
| **Ontologia** | Owlready2, OWL 2 DL |
| **Raciocínio** | HermiT, Pellet |
| **Interface** | Python CLI |
| **Persistência** | RDF/XML |

## Diferenciais da Versão Refatorada

1. **Integração Central do LLM**: O OpenAI GPT-4 não é apenas um complemento, mas o coração do sistema de NLU
2. **Pipeline Claro**: 5 agentes especializados com responsabilidades bem definidas
3. **Rastreabilidade Total**: Cada resultado inclui IRIs e referências à ontologia
4. **Extensibilidade**: Fácil adicionar novos agentes ou modificar comportamentos
5. **Produção-Ready**: Código estruturado, configurável e documentado

## Próximos Passos Recomendados

1. **Validação**: Testar com dados clínicos reais
2. **Otimização**: Cachear resultados frequentes de NLU
3. **Expansão**: Adicionar mais tipos de consultas clínicas
4. **Integração**: Conectar a sistemas de EHR existentes
5. **Monitoramento**: Implementar logging e métricas de confiança

## Conclusão

O MORA refatorado representa um avanço significativo na democratização do acesso a bases de conhecimento ontológicas complexas. Ao integrar profundamente um agente LLM do OpenAI, o sistema agora é capaz de compreender nuances da linguagem humana e fornecer respostas contextualizadas, precisas e fundamentadas em evidências semânticas.

Esta arquitetura estabelece um paradigma robusto e extensível para a construção de sistemas inteligentes em domínios especializados como medicina e saúde pública.

---

**Versão**: 2.0.0  
**Data**: 09 de Dezembro de 2025  
**Pronto para Entrega ao Orientador**
