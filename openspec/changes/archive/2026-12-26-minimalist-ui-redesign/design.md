# Design

## Context

Veja proposal.md (Why). Estado atual relevante:

- Toda a aparência vive em dois pontos: `.streamlit/config.toml` (tema Streamlit) e `views/theme.py` (tokens CSS via `GLOBAL_CSS`, já compartilhado e testado por `tests/test_theme.py`). As views não devem ganhar `<style>` próprio (teste existente proíbe).
- O acento atual `#00d4ff` aparece no theme, nos tokens CSS (header button, sumário, borda de fallback, botão de copiar) e no estilo do `option_menu` em `streamlitApp.py`.
- O `option_menu` horizontal carrega o roteamento bidirecional (`manual_select` + `on_change` + query params), coberto por `tests/test_app_navigation.py`. Os ícones são Bootstrap Icons passados pela tupla `NAV_ITEMS`.
- Emojis estão espalhados por `streamlitApp.py` (sidebar/nav), as quatro views, `views/components.py` (fallback, selo, metadados, copiar link), `data/profile.yaml` (`page_icon: "🚀"`) e cabeçalhos do `README.md`. Posts e vitrine estática não têm emoji.
- Testes que fixam strings com emoji: `tests/test_config.py` (default/override de `page_icon == "🚀"`) e `tests/test_blog_editorial.py` (`startswith("⭐ Destaque · ")`).

## Goals / Non-Goals

**Goals:**
- Uma única paleta contida (base neutra escura + um acento sóbrio) refletida em `config.toml`, `theme.py` e estilos do nav.
- Zero emoji em qualquer superfície renderizada pela aplicação, com um teste de regressão que falhe se emoji reaparecer no código das views/orquestrador.
- Hierarquia editorial limpa: títulos e seções por tipografia (peso/tamanho/divisores), não por ícones ou caixas coloridas.
- Roteamento, conteúdo dos posts, contato e vitrine estática intactos.

**Non-Goals:**
- Substituir o `option_menu` por navegação própria (risco alto no roteamento testado, ganho visual baixo).
- Tema claro, favicon customizado, imagens/capas novas, redesign da vitrine estática (`site/`), alteração de posts.
- Remover setas tipográficas `←`/`→` dos botões: são caracteres tipográficos, não emoji, e preservam a affordância de navegação.

## Decisions

### 1. Paleta: base neutra escura + acento `#60a5fa`

| Token | Valor atual | Valor novo |
|---|---|---|
| `backgroundColor` | `#0e1117` | `#0e1117` (mantido) |
| `secondaryBackgroundColor` | `#1a1a1a` | `#161b22` |
| `textColor` | `#fafafa` | `#e6edf3` |
| `primaryColor` (acento) | `#00d4ff` | `#60a5fa` |
| Texto secundário (tokens CSS) | `#8f9aa8` | `#8b949e` |
| Bordas (tokens CSS) | ciano translúcido | `#30363d` |

Racional: mantêm a base escura existente (zero risco de quebra de contraste) e trocam apenas o acento por um azul sóbrio com bom contraste sobre `#0e1117`; os tons neutros seguem convenções de produto profissional (padrão GitHub dark), reforçando sobriedade. Alternativa rejeitada: paleta monocromática sem acento — links e estado ativo ficariam sem sinalização clara.

### 2. Nav: manter `option_menu` com slots de ícone vazios

Passar `icons=["", "", "", ""]` (ou equivalente via `NAV_ITEMS`) e ajustar o dict `styles`: container transparente sem borda, `nav-link` sem `text-transform: uppercase` e cor secundária, `nav-link-selected` com peso normal + `border-bottom: 2px solid <acento>` (sem fundo preenchido). Racional: preserva `manual_select`/`on_change`/query params exatamente como estão (cobertura de testes existente); alternativa rejeitada: navegação HTML própria, que exigiria reimplementar e testar o roteamento bidirecional.

### 3. Sidebar sem caixa `st.success`

Trocar `st.success("**Parcerias e Negócios**")` por cabeçalho markdown simples (`**Parcerias e Negócios**` ou `####`), manter `st.divider()` como separador, remover emoji dos três `link_button` e do título "Atuação & Disponibilidade". Os bullets de destaques permanecem.

### 4. Alertas coloridos só para sistema

- Mantêm `st.info`/`st.success`/`st.warning`: resultados do formulário de contato, estados vazios ("nenhum artigo/projeto encontrado"), avisos de slug inválido.
- Viram container neutro (`st.container(border=True)` ou markdown com borda via token CSS) ou texto simples: listas de stack na home, bloco "Diferencial", CTA "Precisa de uma solução personalizada?" no portfólio, dica de negócio no contato e o convite "Quer aplicar esta arquitetura?" no fim do artigo.
- Racional: `st.container(border=True)` já é usado nos cards e não exige CSS novo; alternativa rejeitada: classe CSS dedicada de "nota", que adicionaria um token sem ganho real.

### 5. Metadados e selos em texto puro

- Card: caption `f"{date_label} · {reading_time_minutes} min de leitura · {category}"`; fallback de capa vira `Artigo técnico` (borda sólida `#30363d`, sem tracejado ciano); selo `Destaque · ` sem estrela; botão `Copiar link` com feedback `Link copiado` (sem `✓`).
- Artigo dedicado: mesma linha de metadados + `Atualizado em DD/MM/YYYY`.
- `page_icon` em `data/profile.yaml` vira `""` (config já trata vazio com fallback seguro; a aba usa o ícone padrão do Streamlit).

### 6. Teste de regressão contra emoji

Adicionar teste que percorre o fonte de `streamlitApp.py` e `views/*.py` com regex de faixa Unicode de emoji e falha se encontrar algum (posts e `scripts/` fora da varredura). Racional: é a garantia mecânica de que a regra da spec sobrevive a futuras edições; alternativa rejeitada: varrer strings renderizadas via `AppTest` apenas — cobre menos superfícies (ex.: estados não exercitados) e é mais frágil.

## Risks / Trade-offs

- [Nav sem ícones fica menos "picável"] → o estado ativo com acento + peso preservam a orientabilidade; é a escolha minimalista pedida.
- [Textos de botão encurtados podem mudar asserções de teste] → mapear todas as asserções de string em `tests/` antes de editar (já identificadas: `test_config.py`, `test_blog_editorial.py`; demais revisadas no task 5).
- [`option_menu` com ícone vazio pode renderizar espaço-resíduo] → validar visualmente via `AppTest` (elemento continua clicável e roteando); se residual, reduzir font-size do slot no `styles`.
- [Perda de "energia visual" para alguns visiteurs] → trade-off assumido: posicionamento profissional sênior prevalece; conversão continua apoiada em CTAs textuais claros.

## Migration Plan

1. Implementar por camadas: tokens/tema → orquestrador/sidebar/nav → views → components → profile/README → testes.
2. Rodar `./venv/bin/pytest` após cada camada; suíte completa no final.
3. Sem migração de dados: nenhuma mudança em posts, YAML de projetos ou segredos. Rollback trivial via `git revert` (mudanças puramente apresentacionais).

## Open Questions

- Nenhum bloqueante. O tom exato do acento (`#60a5fa`) pode ser refinado pelo autor após ver o resultado, sem alterar specs ou tasks.