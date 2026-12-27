# Proposal

## Why

A interface atual comunica de forma dispersa: emojis em títulos, botões, metadados de cards, ícones de navegação e alertas coloridos (`st.info`/`st.success`/`st.warning`) usados como caixas de conteúdo, além de um ciano vibrante (`#00d4ff`) aplicado a links, sumário, bordas e navegação em caixa alta. O resultado parece um painel de demonstração, não um portfólio profissional. Para posicionar o site como vitrine de consultoria sênior, a linguagem visual precisa de hierarquia contida, tipografia limpa e ausência total de emoji nas superfícies da aplicação.

## What Changes

- Remover todos os emojis das superfícies da aplicação: títulos e subtítulos das views, botões e `link_button`, metadados de cards de post (data/leitura/categoria), selo de destaque, sidebar (títulos e links), fallback de capa, botão de copiar link, mensagens de dica/CTA e o ícone da aba do navegador (`page_icon: "🚀"` em `data/profile.yaml`).
- Substituir a paleta de destaque ciano `#00d4ff` por uma paleta contida: base neutra escura já existente + um único acento sóbrio (azul-ardósia `#60a5fa`) aplicado de forma consistente em links, estados ativos e detalhes; tokens CSS centralizados em `views/theme.py` passando a expressar essa paleta.
- Redesenhar a navegação superior: manter o `option_menu` horizontal (roteamento existente intacto) porém sem ícones, sem `text-transform: uppercase` e com estado ativo sutil (peso/underline fino em vez de borda ciano de 3px + negrito).
- Reduzir ruído de feedback: `st.info`/`st.success`/`st.warning` permanecem apenas para mensagens reais de sistema (resultado do formulário, estados vazios, avisos de filtro); blocos de conteúdo comercial ("Diferencial", listas de stack, CTA de rodapé do portfólio, dica de negócio) migram para containers neutros com borda ou markdown simples.
- Metadados de cards e do artigo em texto puro com separador `·` (ex.: `12/03/2026 · 8 min de leitura · IA & RAG`); selo de destaque vira texto discreto ("Destaque") sem estrela; botão de copiar link passa a "Copiar link" / "Link copiado".
- Ajustar testes que fixam strings com emoji (`tests/test_config.py`, `tests/test_blog_editorial.py`) e limpar emojis dos cabeçalhos do `README.md`.
- **BREAKING**: nenhum. Conteúdo dos posts, frontmatter, roteamento por query params, formulário de contato e gerador da vitrine estática (que já não usa emoji) permanecem inalterados.

## Capabilities

### New Capabilities
- `interface-visual-identity`: linguagem visual única da aplicação — superfícies de UI sem emoji, paleta neutra com acento único e tokens compartilhados, navegação textual e uso restrito de alertas coloridos a mensagens de sistema.

### Modified Capabilities
- `site-navigation-and-config`: o requisito de tema explícito passa a exigir a paleta contida (acento sóbrio, sem ciano vibrante) e a navegação superior passa a ser textual, sem ícones nem caixa alta.
- `blog-editorial-presentation`: o card de post e a leitura dedicada passam a exibir metadados em texto puro (sem emoji) e o selo de destaque como marcação textual discreta.

## Impact

- **Arquivos modificados**: `streamlitApp.py` (sidebar, nav, page_icon), `views/theme.py` (tokens CSS), `views/home.py`, `views/blog.py`, `views/portfolio.py`, `views/contato.py`, `views/components.py`, `.streamlit/config.toml` (paleta), `data/profile.yaml` (`page_icon`), `README.md` (cabeçalhos sem emoji).
- **Arquivos criados**: nenhum (o redesign vive nos módulos existentes).
- **Testes atualizados**: `tests/test_config.py` (`page_icon`), `tests/test_blog_editorial.py` (selo sem estrela), e revisão de asserções de texto em `tests/test_home.py`, `tests/test_components.py`, `tests/test_app_navigation.py`, `tests/test_theme.py` conforme novas strings.
- **Dependências**: nenhuma nova; `streamlit-option-menu` permanece com ícones vazios.
- **Fora de escopo**: conteúdo dos posts em `posts/*.md` (autorais), tema claro da vitrine estática (`scripts/generate_static_site.py`, já sóbrio) e o gerador estático em si.