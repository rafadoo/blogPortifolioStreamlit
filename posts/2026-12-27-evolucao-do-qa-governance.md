---
title: "A evolução do QA Governance: de script monolítico a painel executivo de qualidade"
date: 2026-12-27
category: "ERP & Gestão"
tags: ["Streamlit", "Supabase", "QA", "OpenSpec", "PDF", "Python"]
summary: "Como um script Streamlit de 224 linhas se tornou uma plataforma de governança de QA com rastreabilidade N:N, evidências validadas, dashboard executivo e relatório PDF — conduzida por especificações e 78 testes automatizados."
published: true
featured: false
cover: "images/capa_2026-12-27-evolucao-do-qa-governance.png"
updated: 2026-12-27
---

# A evolução do QA Governance: de script monolítico a painel executivo de qualidade

## Contexto

Trabalhar com qualidade foi o que me introduziu profissionalmente com programação, por isso esse projeto é feito com muito carinho, com ele também iniciei o desenvolvimento com Spec-Driven Development.

O QA Governance nasceu em fevereiro de 2026 para resolver uma necessidade simples de acompanhamento de sprints: centralizar, em um único painel web, critérios de aceite (`CA-XXX`), casos de teste (`CT-XXX`), execução, defeitos, evidências e o relatório final entregue ao time. A primeira versão era um único `QaGovernance.py` com 224 linhas e sete dependências, apoiado em Supabase (PostgREST + Storage) e Streamlit.

O fluxo funcionava, mas a expansão gradual (aba de bugs, ajustes de títulos, refatorações do PDF) transformou o arquivo em um monolito de 421 linhas com problemas estruturais que começaram a ameaçar a confiabilidade dos dados:

- **Persistência destrutiva:** salvar grade fazia `delete().eq("exec_id", ...)` seguido de `insert()` linha a linha em `criterios` e `casos_teste`; uma falha parcial podia apagar o ciclo inteiro, e `NaN` do pandas quebrava a serialização JSON.
- **Integridade e segurança:** `float('nan')` em `id_externo` era avaliado como truthy e marcava bugs sem integração como `"Integrado"`; a coluna `funcionalidade` não era atualizada na edição de bugs; a senha ficava em texto plano e permanecia em `st.session_state["user"]`.
- **Interface e PDF frágeis:** o bloco "Indicadores de Defeitos" vazava para fora da aba Dashboard; gerar PDF em ciclos sem casos levantava `NameError` (`fig_pie`/`fig_bar` indefinidos); o cache `pdf_final` não era invalidado ao trocar de ciclo; descrições eram cortadas em 57 caracteres (`desc[:57]...`), a data da capa usava `y=250` fixo, a seção de defeitos e a cobertura N:N estavam ausentes e não havia paginação.
- **Sem rede de proteção:** não havia `pytest` instalado no `./venv`, nem separação entre regras de negócio, acesso a dados e interface.
- **Divergência de ambiente:** o desenvolvimento usava Python 3.12 local e o deploy, Streamlit Cloud com Python 3.13. Com `plotly` sem pinagem, o `plotly >= 6.0.0` rejeitava `kaleido==0.2.1` e abortava a exportação dos gráficos com `RuntimeError: Image export requires the Kaleido package, v1.0.0 or greater`. Mais tarde, um módulo `dashboard.py` em cache no Cloud produziu `TypeError: render_dashboard_tab() got an unexpected keyword argument 'df_crits'`.

Evoluir isso sem especificação e sem testes significava repetir correções manuais a cada sprint. A decisão foi impor um fluxo **Spec-Driven Development (SDD)** e reconstruir o sistema por camadas, uma mudança arquivada por vez.

## Solução

Todas as mudanças passaram por `openspec/changes/<nome>/` (`proposal.md`, `design.md`, specs delta e `tasks.md`), com aprovação explícita antes de tocar em arquivos `.py`, e execução sempre no ambiente local:

```bash
./venv/bin/pip install -r requirements.txt -r requirements-dev.txt
./venv/bin/pytest -v
./venv/bin/python -m py_compile QaGovernance.py
./venv/bin/streamlit run QaGovernance.py
```

### 1. Auditoria, modularização e segurança (`2026-12-06-auditoria-e-melhorias`)

`QaGovernance.py` foi reduzido ao papel de orquestrador (configuração, login, sidebar, carga de dados e abas), com as responsabilidades distribuídas em `app/config.py`, `app/supabase_client.py`, `app/repositories/` (auth, cycles, criteria, tests, links, bugs, evidence), `app/services/` (qa_logic, importers, media_validation, charts, pdf_report) e `app/ui/` (login, sidebar, components, tabs).

As correções de integridade e segurança incluíram:

- **Sincronização por diff** (`diff_records_by_key` em `app/services/qa_logic.py`) com upsert em vez de apagar e reinserir, além de sanitização de `NaN`/`None` antes de enviar ao PostgREST.
- **Autenticação `scrypt`** com salt aleatório (`scrypt$<salt>$<digest>`, `N=16384`, `r=8`, `p=1`) e `sanitize_user_session`, que remove `senha` da sessão. Usuários legados têm o hash migrado automaticamente no primeiro login válido, sem quebrar contas existentes.
- **Tratamento padronizado de erros** em `execute_query` (`RepositoryError`, `SecretsConfigError`, `SupabaseConnectionError`), validação de campos obrigatórios e seleção de ciclo por `id` único (evitando colisão entre sprints de mesmo título).
- **UTF-8 real no PDF** com fontes DejaVuSans TTF versionadas em `assets/fonts/`, limpeza garantida de temporários e verificação de `raise_for_status()`/`Content-Type` no download de evidências.

### 2. Estabilização da matriz de renderização (`2026-12-06-correcaoPDF`)

A saída foi fixar uma combinação compatível em `requirements.txt`:

```text
plotly>=5.24.0,<6.0.0
kaleido==0.2.1
```

`kaleido==0.2.1` embute o binário de renderização e dispensa Chrome/Chromium no container (o `packages.txt` com dependência de Chromium foi removido). A exportação estática saiu da UI e foi para `app/services/charts.py` (`export_execution_charts_png`, com `ChartExportError`), e a aba Exportar passou a **degradar graciosamente**: se o ambiente não renderizar os PNGs, emite `st.warning` com diagnóstico de versões e entrega o PDF completo com uma nota no Sumário Executivo. Um teste de integração com `DataFrame` não vazio passou a cobrir a renderização real — a lacuna que permitira o bug escapar dos 38 testes anteriores.

### 3. Produtividade e validação de mídia (`2026-12-06-ux-produtividade-qa`)

Para reduzir digitação linha a linha, entraram templates de critérios e testes e autopreenchimento contextual em `app/config.py` e `app/services/qa_logic.py`, importação em lote de CSV/JSON/XLSX (`app/services/importers.py` + `openpyxl`) com pré-visualização e estratégias explícitas para IDs duplicados (ignorar, atualizar ou gerar novos), além de clonagem de casos e de ciclos inteiros.

A **Execução Rápida** concentrou troca de status, observação, vínculo de critérios, atalho para registrar bug e upload direto de evidência. Antes de enviar qualquer arquivo ao Storage, `app/services/media_validation.py` valida extensão, limite de 5 MB, MIME informado, *magic bytes* PNG/JPEG, decodificação via `Image.verify()` e coerência entre extensão, MIME e conteúdo real.

### 4. Rastreabilidade N:N e aba Evidências (`2026-12-06-rastreabilidade-evidencias-qa`)

A migração idempotente `migrations/001_criterio_caso_vinculos.sql` criou `public.criterio_caso_vinculos` com escopo por `exec_id`, `UNIQUE` composta em `criterios(exec_id, crit_id)` e `casos_teste(exec_id, test_id)`, FKs compostas `ON DELETE CASCADE`, índices e RLS. Sobre ela, `app/repositories/links_repo.py` e `build_criteria_coverage_df` passaram a calcular cobertura e status consolidado por critério, com filtros "somente sem vínculo" nas duas abas e proteção de vínculos que possuem evidências.

A nova aba **Evidências** permite consultar por caso e status, ampliar e baixar anexos, e a Execução Rápida lista as evidências já vinculadas ao caso em foco. Toda alteração de vínculos ou evidências invalida `st.session_state["pdf_final"]`.

### 5. Sincronização de estado na UI (`2026-12-06-refinamento-ui-rastreabilidade-evidencias`)

Widgets Streamlit com `key` persistente guardavam seleções antigas quando o dado mudava em outra aba, na grade ou na importação. O helper `sync_widget_state` (`app/ui/components/state_sync.py`) compara uma assinatura do estado do servidor e só ressincroniza o widget quando ela muda, preservando edições locais não salvas. Salvamentos e uploads passaram a disparar `st.rerun()` com mensagem flash, e a invalidação do cache do PDF foi estendida a criação e clonagem de critérios e casos.

### 6. Gestão de projetos, dashboard executivo e PDF completo (`2026-12-07-melhoria-de-gestao`)

A migração `migrations/002_ciclos_gestao_metadados.sql` adicionou `projeto`, `status_ciclo` (padrão `'Em Andamento'`) e `descricao` a `execucoes`, com fallback retrocompatível na aplicação. A sidebar ganhou busca, ordenação por ciclos recentes, edição/arquivamento e clonagem que também replica os vínculos N:N.

No dashboard, `compute_cycle_health_summary` e `build_module_health_df` consolidam KPIs (taxa de execução, aprovação, cobertura N:N, falhas/bloqueios, bugs abertos/críticos), semáforo de prontidão (`Apto para Liberação`, `Com Bloqueios / Atenção`, `Em Andamento`, `Sem Execução`, `Sem Casos de Teste`), saúde por módulo e visão geral de projetos/ciclos. Os gráficos em `app/services/charts.py` agregam contagens antes de plotar e quebram/abreviam rótulos longos com texto completo no hover.

O `QAReport` (`app/services/pdf_report.py`) foi reescrito com células multi-linha e quebra de tokens longos, capa dinâmica, KPIs no sumário, cobertura N:N na tabela de critérios, seção dedicada de defeitos, vínculos no detalhamento dos testes, escala proporcional de gráficos/evidências, rodapé `Página X de Y` e download sanitizado (`QA_{slug}.pdf`).

### 7. Resiliência a deploy inconsistente (`2026-12-07-corrige-dashboard-df-crits`)

Para o `TypeError` causado por módulo em cache no Streamlit Cloud, `QaGovernance.py` passou a inspecionar a assinatura do renderizador com `inspect.signature` (`_dashboard_accepts_context`). Se o módulo implantado for antigo, a aplicação renderiza a visão básica e exibe aviso em português orientando reiniciar/reimplantar, em vez de derrubar a tela; com o módulo atual, o painel completo é exibido sem avisos espúrios.

## Resultados

- **Estrutura:** de 224 linhas em um único arquivo (fevereiro) e 421 linhas no ápice do monolito para **193 linhas** de entrypoint + **5.740 linhas** em `app/`, organizadas em 7 repositórios, 5 serviços e abas/componentes de UI.
- **Qualidade automatizada:** de zero testes para **78 casos aprovados** (`./venv/bin/pytest -q`), distribuídos entre regras puras (`test_qa_logic.py`), integração de repositórios (`test_supabase_and_repos.py`) e PDF/UI com `AppTest` (`test_pdf_and_ui.py`), incluindo renderização real de gráficos com `kaleido`.
- **Processo:** **8 mudanças OpenSpec arquivadas**, **78 tarefas concluídas** e **6 capabilities** vivas em `openspec/specs/`, com regras de ambiente e SDD registradas em `AGENTS.md`. Documentação de operação (`README.md`) e guia de usuário (`CASO_DE_USO.md`) alinhados às seis abas atuais.
- **Dados e entrega:** 2 migrações SQL idempotentes, rastreabilidade N:N com integridade referencial e RLS, upload de evidências validado antes do Storage, e relatório PDF completo com UTF-8, defeitos, cobertura e paginação — com degradação graciosa se o motor de gráficos falhar.
- **Aprendizados:** (1) pinar a matriz de dependências de renderização é essencial em PaaS — `plotly < 6` + `kaleido==0.2.1` eliminou a dependência de Chromium e o `RuntimeError` em produção; (2) cache de módulos no Cloud exige chamadas defensivas com diagnóstico visível ao usuário; (3) no Streamlit, estado persistente e cache de artefatos precisam de invalidação explícita e assinaturas de sincronização; (4) migrações idempotentes com fallback tornam a evolução do schema segura para bases já populadas; (5) escrever a especificação antes do código transformou auditorias corretivas em um histórico rastreável de decisões, com testes como contrato de regressão a cada sprint.
