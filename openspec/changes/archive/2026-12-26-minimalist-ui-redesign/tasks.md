# Tasks

## 1. Tema e tokens visuais

- [x] 1.1 Atualizar `.streamlit/config.toml` com a paleta contida (`secondaryBackgroundColor = "#161b22"`, `textColor = "#e6edf3"`, `primaryColor = "#60a5fa"`), mantendo `base = "dark"` e o fundo `#0e1117`.
- [x] 1.2 Atualizar `views/theme.py`: substituir todo `#00d4ff`/ciano translúcido pelos tokens novos (acento `#60a5fa`, borda `#30363d`, texto secundário `#8b949e`); fallback de capa com borda sólida e fundo neutro; sumário com borda lateral discreta; botão de copiar link com borda neutra e acento em hover. Verificar com `tests/test_theme.py` e `AppTest` (renderização sem exceção e `blog-cover-fallback` presente).

## 2. Orquestrador: sidebar e navegação

- [x] 2.1 Em `streamlitApp.py`, substituir a caixa `st.success("**Parcerias e Negócios**")` por cabeçalho simples e remover emoji dos `link_button` ("Agendar Consultoria", "GitHub Oficial" → "GitHub", "LinkedIn") e de "Atuação & Disponibilidade".
- [x] 2.2 Em `streamlitApp.py`, esvaziar os slots de ícone do `option_menu` (ícones vindos de `NAV_ITEMS` ou lista paralela vazia) e ajustar `styles`: container sem fundo preenchido, `nav-link` sem `text-transform: uppercase` em cor secundária, `nav-link-selected` com peso normal e `border-bottom: 2px solid #60a5fa`. Verificar com `tests/test_app_navigation.py` (roteamento bidirecional e deep links inalterados).

## 3. Views sem emoji e com caixas neutras

- [x] 3.1 `views/home.py`: remover emoji de títulos ("Localização", pilares "IA & RAG", "ERP & Gestão", "Automação (n8n)", "Stack de Infraestrutura & Confiança", "DevOps & OS", "Bancos de Dados", "Últimos artigos") e do botão GitHub; converter listas de stack de `st.info`/`st.success` e o bloco "Diferencial" de `st.warning` em `st.container(border=True)` ou markdown neutro.
- [x] 3.2 `views/blog.py`: remover emoji de "Insights & Tecnologia", da linha de metadados do artigo (usar ` · ` e "Atualizado em DD/MM/YYYY"), de "Continue lendo" e do convite final; converter o `st.info` "Quer aplicar esta arquitetura?" em bloco neutro; manter alertas apenas para slug inválido e filtros vazios.
- [x] 3.3 `views/portfolio.py`: remover emoji de "Desafio", "Arquitetura & Solução", "Resultados & Entregas", botões ("Ver código no GitHub", "Acessar demo", "Agendar diagnóstico"), caption "Pilar:" e do selo "⭐ Destaque · " na lista; converter o `st.success` final em bloco neutro.
- [x] 3.4 `views/contato.py`: remover emoji do título, dos canais ("Agendar reunião (Calendly)", "Conectar no LinkedIn", "Portfólio no GitHub"), de "Horário de Atendimento" e da dica final (bloco neutro); manter alertas coloridos apenas para o resultado do envio do formulário.
- [x] 3.5 `views/components.py`: fallback de capa "Artigo técnico" sem emoji; selo de destaque "Destaque · " sem estrela; metadados do card como `f"{date_label} · {reading_time_minutes} min de leitura · {category}"`; botão "Copiar link" com feedback "Link copiado".

## 4. Perfil e documentação

- [x] 4.1 Definir `page_icon: ""` em `data/profile.yaml` e confirmar que `core/config.py` já trata vazio com fallback seguro (nenhuma mudança de código esperada aqui).
- [x] 4.2 Remover emojis dos cabeçalhos e seções do `README.md`, mantendo o conteúdo técnico intacto.

## 5. Testes

- [x] 5.1 Atualizar `tests/test_config.py` (asserções de `page_icon` para `""`) e `tests/test_blog_editorial.py` (selo esperado `"Destaque · Antigo Em Destaque"` sem estrela).
- [x] 5.2 Revisar asserções de texto em `tests/test_home.py`, `tests/test_components.py`, `tests/test_app_navigation.py`, `tests/test_page_title.py` e demais afetados pelas novas strings; ajustar apenas o necessário.
- [x] 5.3 Adicionar teste de regressão que varre o fonte de `streamlitApp.py` e `views/*.py` com regex de faixa Unicode de emoji e falha se encontrar algum (posts e scripts fora da varredura).
- [x] 5.4 Executar `./venv/bin/pytest` completo e conferir que as quatro páginas renderizam sem exceções via `AppTest`.

## Workflow follow-up

- Revisar visualmente o app (`./venv/bin/streamlit run streamlitApp.py`) e refinar o tom do acento se desejado (apenas valores em `config.toml`/`theme.py`).
- Ao aprovar a implementação, arquivar a change com o workflow `openspec-archive-change` para sincronizar as specs principais.