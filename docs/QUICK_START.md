# 🎯 Guia Rápido de Início - MORA System

## ⚡ 5 Passos para Rodar em 10 Minutos (Windows)

### 1. **Preparar Ambiente** (2 min)
```bash
# Abra PowerShell como ADMIN
# Navegue para a pasta do projeto
cd C:\Users\seu-usuario\mora-system

# Crie venv
python -m venv venv

# Ative venv
venv\Scripts\Activate.ps1
```

### 2. **Instalar Dependências** (5 min)
```bash
# Atualize pip
pip install --upgrade pip

# Instale requirements
pip install -r requirements.txt
```

⏳ *Pode demorar - baixando embeddings (500MB)*

### 3. **Configurar .env** (1 min)
```bash
# Copie template
copy .env.example .env

# Edite .env com seu editor
# Ajuste:
# - OPENAI_API_KEY (ou use Ollama local)
# - ONTOLOGY_PATH=data/ontology/Ontologia_MORA.xml
```

### 4. **Preparar Dados** (1 min)
```bash
# Crie pastas
mkdir data\ontology data\documents data\test_data logs

# Copie sua ontologia
copy seu-arquivo\Ontologia_MORA.xml data\ontology\Ontologia_MORA.xml
```

### 5. **Rodar o Sistema** (1 min)
```bash
python -m demo.cli_interface

# Veja o banner e menu
mora> inspect-onto
mora> test-flow
mora> query Sua pergunta
```

---

## 📁 Estrutura Mínima de Arquivos

Seu projeto deve ter esta estrutura:

```
mora-system/
├── venv/                          ← Ambiente virtual (criado automaticamente)
├── data/
│   ├── ontology/
│   │   └── Ontologia_MORA.xml    ← SEU ARQUIVO
│   ├── documents/                 ← Adicione PDFs/Markdown aqui
│   └── test_data/
├── src/                           ← Código Python (fornecido)
├── demo/
│   └── cli_interface.py           ← CLI (fornecido)
├── logs/                          ← Criado automaticamente
├── requirements.txt               ← Dependências (fornecido)
├── .env.example                   ← Template (fornecido)
├── .env                           ← SEU arquivo de config
├── README.md                      ← Fornecido
└── INSTALL_WINDOWS.md             ← Fornecido
```

---

## 🔑 Variáveis Essenciais

Edite `.env`:

```env
# OBRIGATÓRIO
ONTOLOGY_PATH=data/ontology/Ontologia_MORA.xml

# Se usar OpenAI
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-seu-key-aqui

# Se usar Ollama (gratuito)
LLM_PROVIDER=local
LOCAL_LLM_URL=http://localhost:11434
LOCAL_LLM_MODEL=llama2
```

---

## 🏃 Comandos de Teste Rápido

```bash
# Dentro do venv ativo:

# 1. Inspecionar ontologia
mora> inspect-onto

# 2. Verificar consistência (HermiT)
mora> check-consistency

# 3. Ver Competency Questions
mora> list-cq

# 4. Teste completo
mora> test-flow

# 5. Sua primeira query
mora> query Quais pacientes têm TB-MDR?

# 6. Sair
mora> exit
```

---

## ❌ Erros Comuns e Soluções

| Erro | Causa | Solução |
|------|-------|---------|
| `ModuleNotFoundError: No module named 'src'` | Rodando do caminho errado | `cd mora-system` depois execute |
| `FileNotFoundError: Ontologia_MORA.xml` | Arquivo não existe | Copie para `data/ontology/` |
| `OPENAI_API_KEY not set` | Sem chave configurada | Use Ollama (local) ou configure chave |
| `venv not activated` | Ambiente não ativado | `venv\Scripts\activate.bat` |
| Lentidão na primeira execução | Downloading embeddings | Normal - espere 5-10 min |

---

## 📊 Arquivos Entregáveis para Professor

Quando terminar, compile:

```
ENTREGAVEL/
├── 1_README.md                    ← Instruções
├── 2_INSTALL_WINDOWS.md           ← Setup
├── 3_ARCHITECTURE.md              ← Diagrama arquitetura
├── 4_COMPETENCY_QUESTIONS.md      ← CQs mapeadas
├── 5_TECHNICAL_REPORT.pdf         ← Relatório técnico (6-10 págs)
├── 6_DEMO_VIDEO.mp4              ← Vídeo 5-8 min (3-5 cenários)
├── source_code/                   ← Pasta src/ + demo/
├── ontology/
│   └── Ontologia_MORA.xml
└── test_results/
    ├── competency_tests.log
    ├── consistency_report.txt
    └── metrics.json
```

---

## 🎥 Cenários de Demo Sugeridos

Prepare para demonstração:

**Cenário 1: Inspeção Ontológica**
```
mora> inspect-onto
→ Mostra: classes, propriedades, estatísticas
```

**Cenário 2: Validação**
```
mora> check-consistency
→ Executa HermiT, valida axiomas
```

**Cenário 3: Query TB-MDR**
```
mora> query Quais pacientes têm TB-MDR?
→ Retorna lista com citações (doc + IRI)
```

**Cenário 4: Regime Terapêutico**
```
mora> query Qual regime para TB-XDR?
→ Mostra regime com duração e drugs
```

**Cenário 5: Alertas**
```
mora> query Pacientes com TB ativa sem tratamento
→ Mostra lista com alertas HIGH/MEDIUM/LOW
```

---

## 📚 Documentação Estruturada

| Documento | Conteúdo | Localização |
|-----------|----------|------------|
| **README** | Visão geral do projeto | `README.md` |
| **Instalação** | Setup Windows | `INSTALL_WINDOWS.md` |
| **Arquitetura** | Diagramas e fluxos | `ARCHITECTURE.md` |
| **CQs** | Competency Questions mapeadas | `COMPETENCY_QUESTIONS.md` |
| **Técnico** | Relatório para professor | `docs/TECHNICAL_REPORT.md` |
| **API** | Referência de funções | `docs/API_REFERENCE.md` |

---

## 🛠️ Customização para Seu Domínio

Se quiser adaptar para sua ontologia específica:

### 1. **Atualizar SPARQL Queries**
Arquivo: `src/agents/graph_orchestrator.py`
```python
def translate_query_to_sparql(self, natural_query: str) -> str:
    # Atualize os mapeamentos aqui
```

### 2. **Adicionar Documentos**
```bash
# Coloque PDFs/Markdown em:
data/documents/
```

### 3. **Refinar System Prompts**
Arquivo: `src/config.py`
```python
SYSTEM_PROMPT_DATA_AGENT = "Sua customização..."
```

### 4. **Adaptar Competency Questions**
Arquivo: `src/ontology/loader.py`
```python
def get_competency_questions(self):
    # Adicione suas CQs
```

---

## ✅ Checklist Final

Antes de entregar ao professor:

- [ ] Ambiente virtual criado e ativado
- [ ] Dependências instaladas (`pip install -r requirements.txt`)
- [ ] `.env` configurado com paths corretos
- [ ] Ontologia em `data/ontology/Ontologia_MORA.xml`
- [ ] `mora> inspect-onto` funciona sem erros
- [ ] `mora> test-flow` executa completamente
- [ ] Pelo menos 3 queries de exemplo testadas
- [ ] `mora> check-consistency` passa
- [ ] README.md atualizado com seu nome
- [ ] Relatório técnico escrito (6-10 páginas)
- [ ] Video demo gravado (5-8 minutos)
- [ ] Todos arquivos em GitHub/Drive

---

## 🔗 Links Úteis

| Recurso | Link |
|---------|------|
| Protégé (editar OWL) | https://protege.stanford.edu |
| HermiT Reasoner | http://www.hermit-reasoner.com |
| Pellet (alternativa) | http://clarkparsia.com/pellet |
| Ollama (LLM local) | https://ollama.ai |
| SPARQL Docs | https://www.w3.org/TR/sparql11-query |
| LangGraph | https://python.langchain.com/docs/langgraph |
| OpenAI API | https://platform.openai.com |

---

## 📞 Suporte

- **Erro ao carregar ontologia**: Verifique path em `.env`
- **Lentidão**: Primeira execução é lenta, próximas são rápidas
- **Chave API**: Se não tiver, use Ollama (gratuito)
- **Logs**: Veja `logs/mora_cli.log` para detalhes

---

## 🎓 Para o Professor

**Este projeto implementa:**

✅ **30% Ontologia + DL**
- OWL 2 DL (MORA)
- HermiT/Pellet reasoning
- 5 Competency Questions
- Validação de consistência

✅ **25% Agentes + Orquestração**
- DataAgent (validação)
- AnalysisAgent (inferências)
- InterfaceAgent (consultas)
- LangGraph orchestration

✅ **25% RAG + Grounding**
- FAISS vector store
- SPARQL semantic search
- Hybrid retrieval
- Citações (doc + IRI)

✅ **10% Experimentos**
- Métricas em `utils/metrics.py`
- Testes automatizados
- Logs detalhados

✅ **10% Apresentação**
- README completo
- Code comments
- Diagrama arquitetura
- CLI demo

---

**Boa sorte com seu projeto MORA! 🚀**

Desenvolvido para: **Mestrado - Projeto Integrador**  
Tecnologias: **Python 3.9+, OWL 2 DL, LangGraph, FAISS, HermiT**  
Data: **Dezembro 2024**
