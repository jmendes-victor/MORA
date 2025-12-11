# Documentação Técnica do Sistema MORA (Versão Refatorada)

**Análise de Tuberculose com Sistema Multiagente, Ontologias e Processamento de Linguagem Natural**

**Autor**: Manus AI
**Versão**: 2.0.0
**Data**: 09 de Dezembro de 2025

---

## 1. Introdução

O projeto MORA (Monitoramento de Ontologia para Raciocínio e Análise) é um sistema multiagente avançado, projetado para a vigilância e análise clínica da tuberculose. Esta versão refatorada representa uma evolução significativa da arquitetura original, integrando de forma central um **agente de LLM (Large Language Model) do OpenAI** para capacitar o sistema com um entendimento profundo de linguagem natural (NLU - Natural Language Understanding).

O objetivo principal é permitir que profissionais de saúde interajam com uma base de conhecimento ontológica complexa de forma intuitiva, realizando perguntas em linguagem natural e recebendo respostas precisas, contextualizadas e fundamentadas em evidências semânticas. O sistema traduz a complexidade das consultas ontológicas (SPARQL) e do raciocínio de lógica descritiva (DL) em uma interface de conversação acessível.

Este documento detalha a arquitetura, os componentes, o fluxo de execução e o funcionamento de cada agente especializado no ecossistema MORA refatorado.

## 2. Arquitetura do Sistema

A arquitetura foi redesenhada para seguir um pipeline de processamento linear e lógico, orquestrado pela biblioteca `LangGraph`. Cada etapa do processamento de uma consulta é encapsulada por um agente especializado, garantindo modularidade, manutenibilidade e clareza no fluxo de dados.

O fluxo de execução segue a seguinte sequência:

```mermaid
graph TD
    A[Usuário: Pergunta em Linguagem Natural] --> B(1. NLUAgent);
    B --> C(2. SemanticTranslationAgent);
    C --> D(3. OntologyAnalysisAgent);
    D --> E(4. AnalysisAgent);
    E --> F(5. SynthesisAgent);
    F --> G[Resposta Final Formatada];

    subgraph "Pipeline de Agentes"
        B;
        C;
        D;
        E;
        F;
    end

    subgraph "Base de Conhecimento"
        H(Ontologia MORA - OWL);
        I(Reasoner DL - HermiT/Pellet);
    end

    C --> H;
    D --> H;
    D --> I;
```

| Passo | Agente | Responsabilidade |
| :--- | :--- | :--- |
| 1 | **NLUAgent** | Analisa a pergunta do usuário, extrai intenções e entidades. |
| 2 | **SemanticTranslationAgent** | Traduz a intenção em uma consulta semântica (SPARQL) para a ontologia. |
| 3 | **OntologyAnalysisAgent** | Executa a consulta na ontologia e recupera os dados brutos. |
| 4 | **AnalysisAgent** | Aplica raciocínio clínico e lógico sobre os dados, gerando inferências. |
| 5 | **SynthesisAgent** | Sintetiza todos os dados e análises em uma resposta final clara e formatada. |

## 3. Detalhes dos Agentes

Cada agente é uma instância especializada do `OpenAIAgent`, configurado com um *prompt de sistema* específico que define seu papel, suas capacidades e o formato de sua saída. Essa abordagem garante que o LLM se comporte de maneira previsível e focada em cada etapa.

### 3.1. NLUAgent (Natural Language Understanding)

Este é o ponto de entrada do sistema. Sua função é dissecar a pergunta do usuário, que está em linguagem natural, e convertê-la em uma estrutura de dados que os outros agentes possam entender.

- **Responsabilidades**: 
    - Classificar a **intenção** principal (ex: `search`, `analysis`, `statistics`).
    - Identificar o **tipo de consulta** (ex: `patient`, `disease`, `treatment`).
    - Extrair **entidades nomeadas** (ex: "MDR-TB", "Isoniazida", "Paciente P001").
    - Formular uma **pergunta estruturada** que resume a solicitação.
    - Avaliar a necessidade de **esclarecimentos** se a pergunta for ambígua.

- **Entrada**: `"Qual o tratamento para pacientes com tuberculose multirresistente?"`

- **Saída (JSON)**:
```json
{
  "intent": "search",
  "query_type": "treatment",
  "entities": [
    {
      "type": "DISEASE",
      "value": "tuberculose multirresistente",
      "confidence": 0.98
    }
  ],
  "structured_query": "Buscar o tratamento recomendado para a doença tuberculose multirresistente",
  "confidence": 0.95,
  "clarification_needed": false,
  "clarification_question": null
}
```

### 3.2. SemanticTranslationAgent

Este agente atua como uma ponte entre o mundo da linguagem natural e o mundo formal da ontologia. Ele recebe a análise estruturada do NLUAgent e a traduz em uma consulta que pode ser executada na base de conhecimento.

- **Responsabilidades**:
    - Mapear as entidades e intenções para **classes e propriedades da ontologia** (ex: "tuberculose multirresistente" → `mora:MDR_TB`).
    - Gerar uma **query SPARQL** válida e otimizada.
    - Indicar se a consulta requer a ativação do **raciocinador de lógica descritiva (DL reasoner)**.

- **Entrada**: O JSON gerado pelo NLUAgent.

- **Saída (JSON)**:
```json
{
  "sparql_query": "SELECT ?treatment WHERE { ?treatment rdf:type mora:Treatment . ?treatment mora:treats mora:MDR_TB . }",
  "ontology_classes": ["Treatment", "MDR_TB"],
  "ontology_properties": ["treats"],
  "reasoning_required": true,
  "explanation": "A query busca instâncias da classe Treatment que possuem a propriedade 'treats' apontando para a classe MDR_TB."
}
```

### 3.3. OntologyAnalysisAgent

Este agente é o executor. Ele interage diretamente com a ontologia, utilizando a query gerada pelo agente anterior para recuperar os dados.

- **Responsabilidades**:
    - Conectar-se à ontologia carregada pelo `OntologyLoader`.
    - Executar a query SPARQL.
    - Ativar o raciocinador (HermiT ou Pellet) se solicitado.
    - Coletar e estruturar os resultados brutos (instâncias, IRIs, literais).

- **Entrada**: O JSON gerado pelo SemanticTranslationAgent.

- **Saída**: Uma lista de dicionários representando os resultados da ontologia.

### 3.4. AnalysisAgent

Com os dados brutos em mãos, o AnalysisAgent aplica uma camada de inteligência, usando o LLM para interpretar os resultados no contexto da pergunta original e da ontologia.

- **Responsabilidades**:
    - Analisar os resultados da consulta.
    - Gerar **inferências** com base nas regras e axiomas da ontologia (ex: se um paciente tem MDR-TB, ele é classificado como `HighRisk`).
    - Avaliar a **significância clínica** dos achados.
    - Validar a **consistência** dos dados.

- **Entrada**: Os resultados brutos do OntologyAnalysisAgent.

- **Saída (JSON)**:
```json
{
  "direct_results": [...],
  "inferences": [
    {
      "type": "classification",
      "description": "O tratamento para MDR-TB é considerado um regime de segunda linha.",
      "axioms_used": ["SecondLineRegimen equivalentTo (treats some MDR_TB)"],
      "confidence": 0.99
    }
  ],
  "clinical_significance": "O tratamento para MDR-TB é complexo e requer drogas específicas.",
  "confidence": 0.97
}
```

### 3.5. SynthesisAgent

O último agente do pipeline é responsável por compilar todas as informações coletadas e formatá-las em uma resposta final, coesa e profissional para o usuário.

- **Responsabilidades**:
    - Agregar a resposta direta, as inferências e a análise de significância clínica.
    - Formatar a resposta em **Markdown** para clareza e legibilidade.
    - Incluir **citações** e **IRIs** para rastreabilidade e fundamentação.
    - Explicar o **raciocínio** utilizado de forma simplificada.

- **Entrada**: A análise gerada pelo AnalysisAgent.

- **Saída**: Uma string formatada em Markdown, pronta para ser exibida ao usuário.

## 4. Fluxo de Execução Detalhado

Vejamos um exemplo completo, passo a passo.

1.  **Pergunta do Usuário**: `"Quais pacientes têm tuberculose ativa e não estão em tratamento?"`

2.  **NLUAgent** analisa e gera:
    - `intent`: `alert`
    - `query_type`: `patient`
    - `entities`: `["tuberculose ativa", "sem tratamento"]`

3.  **SemanticTranslationAgent** traduz para a query SPARQL:
    ```sparql
    SELECT ?patient
    WHERE {
      ?patient rdf:type mora:Patient .
      ?patient mora:hasDiagnosis mora:Tuberculosis_Active .
      FILTER NOT EXISTS { ?patient mora:hasTreatment ?treatment . }
    }
    ```

4.  **OntologyAnalysisAgent** executa a query e retorna, por exemplo, a instância `mora:Patient_P007`.

5.  **AnalysisAgent** analisa o resultado e infere:
    - `inference`: "Paciente P007 representa um risco de saúde pública, pois possui uma doença transmissível e não está em tratamento."
    - `clinical_significance`: "Este é um caso prioritário que requer intervenção imediata para iniciar o tratamento e quebrar a cadeia de transmissão."

6.  **SynthesisAgent** formata a resposta final:

    > ### Alerta: Paciente com Tuberculose Ativa sem Tratamento
    >
    > Foi identificado **1 paciente** que corresponde aos critérios de busca:
    >
    > - **Paciente**: P007 (IRI: `http://mora.org/Patient/P007`)
    >
    > #### Análise e Raciocínio
    >
    > O sistema identificou a instância `P007` como sendo do tipo `Patient` e possuindo um diagnóstico de `Tuberculosis_Active`. Uma verificação adicional confirmou a ausência de qualquer relação `hasTreatment` associada a este paciente. De acordo com os axiomas da ontologia, um paciente com tuberculose ativa é considerado transmissível, e a ausência de tratamento representa um alerta clínico e epidemiológico significativo.
    >
    > **Recomendação**: Ação imediata é recomendada para contatar o paciente e iniciar o regime de tratamento apropriado.
    >
    > **Confiança**: 99%

## 5. Como Instalar e Executar

O projeto está estruturado para ser executado com Python e requer uma chave de API da OpenAI.

### 5.1. Requisitos

- Python 3.8+
- Conta da OpenAI com chave de API
- Arquivo da ontologia (`Ontologia_MORA.rdf`)

### 5.2. Passos de Instalação

1.  **Estrutura de Arquivos**: Certifique-se de que o projeto esteja na pasta `MORA_REFACTORED`.

2.  **Instalar Dependências**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configurar Chave de API**:
    - Renomeie ou crie o arquivo `.env`.
    - Adicione sua chave de API da OpenAI:
      ```
      OPENAI_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
      ```

### 5.3. Execução

O sistema pode ser executado através da interface de linha de comando (CLI) interativa.

```bash
python demo/cli_interface.py
```

Após a inicialização, você pode usar o comando `query` para fazer perguntas em linguagem natural:

```
mora> query quais são os tipos de tuberculose?
```

## 6. Conclusão

A refatoração do sistema MORA com uma arquitetura orientada a agentes especializados e a integração profunda de um LLM do OpenAI eleva drasticamente sua usabilidade e poder de análise. O sistema agora é capaz de compreender nuances da linguagem humana, traduzindo-as para o formalismo da ontologia e devolvendo respostas ricas, contextualizadas e acionáveis.

Esta abordagem não apenas democratiza o acesso a bases de conhecimento complexas, mas também estabelece um paradigma robusto e extensível para a construção de sistemas inteligentes em domínios especializados como a medicina e a saúde pública.
