---
title: "Do incidente ao contrato: construindo assistentes RAG multi-contexto com FastAPI, pgvector e Streamlit"
date: 2026-12-27
category: "IA & RAG"
tags: ["FastAPI", "Streamlit", "RAG", "pgvector", "Ollama", "OpenSpec"]
summary: "Como isolamos o banco de testes após um quase-acidente com drop_all e corrigimos a perda de Markdown no streaming SSE, mantendo backend e frontend em contrato único."
published: true
featured: false
cover: "images/capa_assistentes-rag-multi-contexto.png"
updated: 2026-12-27
---

# Do incidente ao contrato: construindo assistentes RAG multi-contexto com FastAPI, pgvector e Streamlit

## Contexto

Esse projeto nasceu a partir dos estudos de RAG e bancos vetoriais, mas também dos sempre presentes aprendizados de suporte, lidar com pessoas é uma arte e um assistente robô deve ser direto. A ideia inicial foi mitigar suportes N1 desnecessários.

O assistente vive no banco de dados, independente da LLM plugada, com controle e privacidade, pensado inicialmente para modelos locais. Durante a homologação do projeto, alguns ajustes finos foram feitos, registro aqui um pouco do refino de usabilidade e da blindagem de testes. Agora um pouco de tecnês.

Este projeto é uma API FastAPI de chat e RAG com **múltiplos assistentes por contexto/domínio** (ERP, Specs SDD, Estudos, Suporte, Áudio/Reuniões). Embeddings e metadados vivem em PostgreSQL com `pgvector`; histórico, cache de respostas e registros de arquivos também são persistidos. O modelo de chat e os embeddings vêm do Ollama, e a interface é feita em Streamlit.

O isolamento é a regra central: toda busca vetorial, listagem de documentos, histórico e cache é restrita a `context_id`, com fallback para a API e 404 quando o contexto é inválido ou inativo.

Dois riscos surgiram durante uma auditoria e uma validação manual:

1. **Risco de apagar produção nos testes.** `app/infra/db.py` cria o `engine` no import a partir de `get_settings()` (em cache). O `tests/conftest.py` usava `os.environ.setdefault("DATABASE_URL", "...55432/fastapi_chat_test")` e chamava `drop_all()`/`create_all()` sem verificar o alvo. Com uma `DATABASE_URL` de produção exportada no shell, o pytest herdava essa URL e apagava as tabelas do banco real. O README já citava `TEST_DATABASE_URL`, mas o código nunca a lia.
2. **Markdown quebrado no streaming.** `/chat/ask-stream-sse` emitia `data: {token}\n\n` presumindo que tokens nunca contêm quebras de linha. Quando o Ollama devolvia algo como `"## Resumo\n\n- **item**"`, o cliente descartava as linhas sem prefixo `data:`, perdendo conteúdo. Somavam-se a isso o cursor `▌` injetado dentro do texto Markdown, a ausência de diretriz de formatação no prompt, `model=""` na edição de contextos e chamadas redundantes a cada rerun do Streamlit.

## Solução

As duas correções foram conduzidas com OpenSpec (proposta → especificação → design → tarefas → aplicação → sincronização → arquivamento), deixando o contrato explícito antes de tocar no código.

### 1. Isolamento do banco de testes e guard de DDL

No topo de `tests/conftest.py`, **antes de qualquer import** de `apiERP`, `app.config` ou `app.infra.db`:

```python
os.environ["DATABASE_URL"] = (
    os.getenv("TEST_DATABASE_URL")
    or "postgresql+psycopg://test@127.0.0.1:55432/fastapi_chat_test"
)
```

A variável dedicada `TEST_DATABASE_URL` sempre sobrescreve `DATABASE_URL` no processo de teste. Antes de `drop_all()`/`create_all()`, a fixture `db_session` chama `assert_test_database(engine)`.

A regra também foi registrada em `AGENTS.md`: DDL destrutivo somente na fixture protegida; operações manuais exigem validação prévia do alvo sem expor credenciais.

### 2. Contrato SSE, Markdown e estabilidade do frontend

O endpoint `/chat/ask-stream-sse` passou a codificar cada token como string JSON:

```python
yield f"data: {json.dumps(token, ensure_ascii=False)}\n\n"
```

O `ApiClient.ask_stream` decodifica com `json.loads`, preservando integralmente `\n`, `\r`, espaços e Unicode; `/chat/ask-stream` declara `text/markdown; charset=utf-8`.

No backend, `build_prompt` passou a incluir a diretriz de Markdown estruturado e `title`/`source_page` dos trechos quando disponíveis. Uma constante `PROMPT_VERSION` entrou na chave do cache de `ChatService`, invalidando respostas antigas sem mexer em `corpus_version` (que continua representando apenas mutação documental).

No frontend:

- `placeholder.markdown(texto)` sem o cursor `▌`, com indicador separado via `st.caption("Gerando resposta…")`;
- `st.rerun()` ao concluir para sincronizar com o histórico persistido;
- `session_id`/`user_id` normalizados com `.strip()` ou um padrão;
- edição de contexto enviando `model: null` quando o campo fica vazio;
- aviso ao acionar "Enviar arquivo" sem seleção;
- estado explícito de busca limpo ao trocar contexto/consulta/tags;
- `list_docs`/`count` consultados só sob demanda.

### 3. Testes como contrato

- `tests/test_database_isolation.py`: bloqueio de URL de produção antes de qualquer `drop_all`, verificação via subprocess de que o engine ignora `DATABASE_URL` de produção.
- `tests/test_chat.py`: prompt com metadados, token com `\n\n` preservado até o cliente SSE e invalidação de cache por versão do prompt.
- `frontend/tests/`: SSE JSON com Markdown multilinha/aspas/acentos, paridade entre streaming e histórico sem cursor, identificadores em branco, `model: null`, aviso sem arquivo, limpeza de busca e chamadas sob demanda.

## Resultados

- Suíte verde: `./venv/bin/pytest -q` → 78 passed (backend + frontend/tests), com PostgreSQL/pgvector real no banco de testes e Ollama/Whisper simulados.
- **Proteção:** configurar `TEST_DATABASE_URL` para host remoto ou banco sem `_test` fora da porta 55432 aborta em ~0,05 s, antes de qualquer conexão ou DDL, sem credenciais na mensagem.
- Paridade de renderização: validação manual no Streamlit com título, lista, negrito e bloco de código confirmou que o Markdown exibido durante o streaming é idêntico ao do histórico após recarregar a página (capturas em `posts/images/chat.png` e `posts/images/doc.png`).
- Documentação alinhada: `README.md`, `MANUAL.md`, `AGENTS.md` e specs consolidadas (`openspec/specs/`) refletem o contrato implementado.

## Aprendizados

- Congelamento de config no import transforma variáveis de ambiente em armadilha silenciosa — isolamento precisa acontecer antes do import e ser protegido por um guard que inspecione o engine, não apenas o `.env`.
- Protocolos orientados a linha como SSE exigem codificação explícita para conteúdo arbitrário.
- Versionar a chave de cache separadamente da versão do corpus evita invalidar dados quando muda apenas a apresentação.