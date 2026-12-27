# Proposal

## Why

O site ainda não exibe uma imagem de capa institucional no topo da aplicação, deixando a área superior acima da navegação vazia (`padding-top: 4rem`) e subutilizando a identidade visual adicionada em `site/capa.png`. Além disso, como `site/` é ignorado pelo `.gitignore` e recriado por `scripts/generate_static_site.py`, ativos visuais do aplicativo colocados apenas em `site/` não chegam ao deploy no Streamlit Cloud.

## What Changes

- Versionar `assets/capa.png` e `assets/avatar.png` (a partir de `site/capa.png` e `site/avatar.png`) e centralizar a resolução em `core/config.py::resolve_site_asset`, priorizando `assets/` com fallback para `site/` e retorno seguro quando ausente.
- Exibir a capa do site no topo de `streamlitApp.py`, acima do menu superior (`option_menu`), em todas as abas (`inicio`, `blog`, `portfolio`, `contato`), omitindo-a apenas durante a leitura dedicada de um artigo válido (`?page=blog&post=<slug>`).
- Apresentar a capa ocupando toda a largura e a borda superior da área principal (removendo o `padding-top` e tornando o `[data-testid="stHeader"]` transparente quando o banner está ativo, com `object-fit: cover` e `object-position: top center` para manter a parte superior da imagem sempre visível), utilizando o controle nativo discreto de tela cheia do `st.image` (como ocorre no avatar), sem botão textual extra abaixo da imagem.
- Adicionar testes unitários e de integração (`tests/test_config.py`, `tests/test_theme.py`, `tests/test_app_navigation.py`) cobrindo resolução de ativos, estilos centralizados, presença/ocultação da capa e renderização sem exceções.
- **BREAKING**: nenhum. Rotas, conteúdo das páginas, leitura de artigos e geração da vitrine estática permanecem compatíveis.

## Capabilities

### New Capabilities

(nenhuma — evolução do shell de navegação/configuração e da identidade visual existentes)

### Modified Capabilities

- `site-navigation-and-config`: passa a incluir a capa institucional no topo do aplicativo acima do menu de navegação (com expansão nativa em tela cheia e ocultação na leitura dedicada de artigo) e a resolução centralizada de ativos visuais versionados em `assets/` com fallback seguro para `site/`.
- `interface-visual-identity`: passa a cobrir a apresentação full-bleed da capa superior com recorte ancorado no topo (`object-position: top center`), borda inferior via `var(--border)` e controle nativo discreto de expansão.

## Impact

- **Novos arquivos**: `assets/capa.png`, `assets/avatar.png`.
- **Arquivos modificados**: `core/config.py` (`ASSETS_DIR`, `resolve_site_asset`), `views/theme.py` (regras full-bleed de `.st-key-site_cover_banner`, header transparente quando ativo e posicionamento do `stElementToolbar`), `streamlitApp.py` (banner de capa com `st.image` e uso de `resolve_site_asset` para avatar e capa), `tests/test_config.py`, `tests/test_theme.py`, `tests/test_app_navigation.py`.
- **Dependências**: nenhuma nova (`st.image` já disponível no Streamlit 1.68.0).
- **Deploy e vitrine estática**: `assets/` segue para o Streamlit Cloud via Git; `scripts/generate_static_site.py` e `.gitignore` permanecem inalterados.
