# 🚀 Guia de Instalação e Execução - Windows

## 📋 Pré-requisitos

- **Python 3.9+** (Download: https://www.python.org/downloads/)
  - ✅ Marque "Add Python to PATH" durante instalação
- **VS Code** (Download: https://code.visualstudio.com/)
- **Git** (Opcional, para versionamento)

## 1️⃣ Setup Inicial (Primeira Vez)

### 1.1 Clonar/Preparar Projeto

```bash
# Crie a pasta do projeto
mkdir mora-system
cd mora-system

# Ou clone do repositório Git
git clone <seu-repo> mora-system
cd mora-system
```

### 1.2 Criar Ambiente Virtual Python

```bash
# Abra PowerShell como administrador (IMPORTANTE!)
# Ou use o CMD

# Criar venv
python -m venv venv

# Ativar venv (Windows PowerShell)
venv\Scripts\Activate.ps1

# OU (Windows CMD)
venv\Scripts\activate.bat

# Você deve ver (venv) no seu prompt
```

❗ **Se receber erro de execução**: Execute no PowerShell como admin:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 1.3 Instalar Dependências

```bash
# Certifique-se de estar em (venv)
pip install --upgrade pip setuptools wheel

# Instalar requirements
pip install -r requirements.txt
```

⏳ Primeira instalação leva 5-10 minutos (download de embeddings)

### 1.4 Configurar Variáveis de Ambiente

```bash
# Copiar template
copy .env.example .env

# Editar .env no VS Code
code .env
```

**Configurações Obrigatórias:**
```env
OPENAI_API_KEY=sk-your-actual-key-here  # Ou deixar vazio se usar Ollama
ONTOLOGY_PATH=data/ontology/Ontologia_MORA.xml
LLM_PROVIDER=openai  # ou "local"
```

### 1.5 Preparar Dados

```bash
# Criar estrutura de pastas
mkdir data\ontology data\documents data\test_data logs

# Copiar sua ontologia
# Coloque Ontologia_MORA.xml em: data\ontology\
```

## 2️⃣ Executar o Sistema

### Opção A: Interface CLI Interativa (Recomendado)

```bash
# Com venv ativado
python -m demo.cli_interface
```

**Comandos disponíveis:**
```
mora> help                    # Ver todos os comandos
mora> inspect-onto           # Inspecionar ontologia
mora> check-consistency      # Verificar consistência (HermiT)
mora> list-cq               # Listar Competency Questions
mora> query Sua pergunta    # Fazer uma query
mora> test-flow             # Executar teste completo
mora> exit                  # Sair
```

### Opção B: Via Jupyter Notebook

```bash
# Instalar Jupyter (já incluído)
jupyter notebook

# Abrir notebooks/01_ontology_inspection.ipynb
```

### Opção C: Via VS Code

```bash
# Abrir pasta no VS Code
code .

# Terminal integrado
Terminal → New Terminal

# Ativar venv
venv\Scripts\activate.bat

# Rodar CLI
python -m demo.cli_interface
```

## 3️⃣ Operação Diária

### Iniciar Dia de Trabalho

```bash
# 1. Abrir pasta no VS Code
code C:\Users\seu-usuario\mora-system

# 2. Abrir Terminal Integrado (Ctrl + `)
# 3. Se venv não estiver ativa:
venv\Scripts\activate.bat

# 4. Rodar sistema
python -m demo.cli_interface

# 5. Usar comandos:
mora> inspect-onto
mora> test-flow
mora> query Sua pergunta aqui
```

### Desativar Ambiente ao Sair

```bash
deactivate
```

## 🔧 Troubleshooting

### Erro: "python: comando não encontrado"
**Solução**: Python não está no PATH
```bash
# Verifique onde Python foi instalado
where python

# Ou instale novamente, marcando "Add to PATH"
```

### Erro: "ModuleNotFoundError: No module named 'src'"
**Solução**: Certifique-se de rodar do diretório raiz
```bash
cd C:\...\mora-system
python -m demo.cli_interface  # Correto
python demo\cli_interface.py  # Errado
```

### Erro: "ONTOLOGY_PATH=data/ontology/Ontologia_MORA.xml not found"
**Solução**: 
```bash
# Copiar arquivo para local correto
copy seu-arquivo\Ontologia_MORA.xml data\ontology\

# Ou ajuste o caminho em .env
ONTOLOGY_PATH=C:\caminho\completo\Ontologia_MORA.xml
```

### Erro: "Executar scripts desabilitado" (PowerShell)
**Solução** (executar como Admin):
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Erro: Importação de `owlready2` ou `rdflib`
**Solução**:
```bash
# Garantir que pip install completou
pip install -r requirements.txt --force-reinstall

# Ou instalar manualmente
pip install owlready2==0.42
pip install rdflib==7.0.0
```

### Lentidão na primeira execução
**Normal**: A primeira execução baixa:
- Embeddings (Sentence-Transformers): ~500MB
- Modelos do transformers: ~100MB
Espere 5-10 minutos.

## 📚 Estrutura do Projeto

```
mora-system/
├── data/
│   └── ontology/
│       └── Ontologia_MORA.xml        ← Coloque sua ontologia aqui
├── src/
│   ├── config.py                      ← Configurações
│   ├── ontology/
│   │   └── loader.py                  ← Carregador OWL
│   └── agents/
│       └── graph_orchestrator.py      ← 3 agentes em LangGraph
├── demo/
│   └── cli_interface.py              ← CLI interativa
├── notebooks/                         ← Jupyter notebooks
├── .env.example                       ← Template
├── requirements.txt                   ← Dependências
└── README.md                          ← Documentação
```

## 🔑 Variáveis de Ambiente Importantes

| Variável | Padrão | Descrição |
|----------|--------|-----------|
| `ONTOLOGY_PATH` | `data/ontology/Ontologia_MORA.xml` | Caminho da ontologia |
| `LLM_PROVIDER` | `openai` | Qual LLM usar: openai, anthropic, local |
| `OPENAI_API_KEY` | *(vazio)* | Chave OpenAI (se usar OpenAI) |
| `LOCAL_LLM_URL` | `http://localhost:11434` | URL do Ollama (se usar local) |
| `VECTOR_STORE_TYPE` | `faiss` | Tipo de vector store |
| `LOG_LEVEL` | `INFO` | Nível de logging: DEBUG, INFO, WARNING |

## 📊 Utilizando com Ollama (Gratuito)

Se não tiver chave OpenAI, pode usar Ollama:

### Instalar Ollama
1. Download: https://ollama.ai
2. Instalar no Windows
3. Abrir PowerShell e rodar:
```powershell
ollama serve
```
4. Em outro terminal:
```powershell
ollama pull llama2
```

### Configurar MORA para Ollama
```env
LLM_PROVIDER=local
LOCAL_LLM_URL=http://localhost:11434
LOCAL_LLM_MODEL=llama2
OPENAI_API_KEY=  # deixar vazio
```

## ✅ Teste de Sucesso

```bash
python -m demo.cli_interface

mora> inspect-onto
# Deve exibir classes, propriedades, estatísticas

mora> test-flow
# Deve executar fluxo completo sem erros

mora> query Quais pacientes com TB ativa não iniciaram tratamento?
# Deve retornar resposta estruturada
```

Se tudo funcionar, **parabéns! 🎉**

## 📞 Suporte

- **Logs**: Verifique `logs/mora_cli.log` para detalhes de erros
- **Debug**: Mude `LOG_LEVEL=DEBUG` em `.env`
- **Documentação**: Ver `docs/` para mais detalhes técnicos

## 🎯 Próximas Etapas

1. ✅ Verificar carregamento da ontologia (inspect-onto)
2. ✅ Executar teste completo (test-flow)
3. ✅ Fazer queries de exemplo
4. ✅ Adicionar documentos em data/documents/
5. ✅ Refinar prompts dos agentes em config.py
6. ✅ Preparar relatório e demo para professor

---

**Desenvolvido para**: Mestrado - Projeto Integrador
**Tecnologia**: Python 3.9+, LangGraph, OWL 2 DL, FAISS RAG
