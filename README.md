# Ingestão e Busca Semântica com LangChain e Postgres

Software de ingestão de PDF e busca semântica usando LangChain, PostgreSQL e pgVector.

## Estrutura do projeto

```
├── docker-compose.yml    # PostgreSQL + pgVector
├── init.sql              # Habilita extensão vector no banco
├── requirements.txt      # Dependências Python
├── .env.example          # Template (OPENAI_API_KEY ou GOOGLE_API_KEY)
├── src/
│   ├── ingest.py         # Script de ingestão do PDF
│   ├── search.py         # Script de busca semântica
│   └── chat.py           # CLI para perguntas ao conteúdo do PDF (inclui prompt de QA)
├── document.pdf          # PDF a ser ingerido (coloque seu arquivo aqui)
└── README.md
```

## Pré-requisitos

- Python 3.x
- Docker e Docker Compose
- Chave de API: OpenAI (`OPENAI_API_KEY`) ou Google (`GOOGLE_API_KEY`)

## Execução

### 1. Banco de dados

```bash
docker compose up -d
```

### 2. Variáveis de ambiente

Copie `.env.example` para `.env` e preencha a chave de API:

```bash
cp .env.example .env
# Edite .env e defina OPENAI_API_KEY= ou GOOGLE_API_KEY=
```

### 3. Ambiente virtual (venv)

**Importante:** use um terminal **fora do Cursor** (terminal do sistema, ex.: Gnome Terminal) para criar o venv. No terminal integrado do Cursor, o comando `python3` pode apontar para o Python do editor e o venv fica inutilizável.

Crie o venv com o Python que você usa no dia a dia (sistema ou pyenv):

```bash
# Opção A: Python do sistema
python3 -m venv venv

# Opção B: Python do pyenv (se você usa pyenv)
# pyenv local 3.14.3   # opcional: fixar versão no projeto
python3.14 -m venv venv
```

Ative o ambiente (opcional; você também pode usar os caminhos diretos abaixo):

```bash
source venv/bin/activate
```

No Windows (PowerShell): `venv\Scripts\Activate.ps1`

### 4. Dependências Python

Use sempre o **pip do venv** para evitar instalar em outro Python:

```bash
./venv/bin/python -m pip install -r requirements.txt
```

Se o venv estiver ativado: `pip install -r requirements.txt`

### 5. Ingestão do PDF

O PDF é dividido em chunks de **1000 caracteres** com **overlap de 150**. Cada chunk é convertido em embedding e armazenado no PostgreSQL (pgVector).

Coloque o arquivo `document.pdf` na raiz do projeto e execute (use o Python do venv):

```bash
./venv/bin/python -m src.ingest
```

Com o venv ativado: `python -m src.ingest`

### 6. Busca / Chat (CLI)

Para fazer perguntas com base no conteúdo do PDF (k=10 trechos, resposta só com base no contexto):

```bash
python src/chat.py
# ou: python -m src.chat
```

Digite a pergunta quando aparecer `PERGUNTA:`; a resposta será exibida em `RESPOSTA:`. Digite `sair` para encerrar.

## Tecnologias

- **Linguagem:** Python  
- **Framework:** LangChain  
- **Banco:** PostgreSQL + pgVector  
- **Orquestração:** Docker Compose  
