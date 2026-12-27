# Tasks

## 1. Ativos versionados e resolução centralizada

- [x] 1.1 Copiar `site/capa.png` para `assets/capa.png` e `site/avatar.png` para `assets/avatar.png`, verificando que ambos os arquivos existem em `assets/` e não estão ignorados pelo Git (`git check-ignore assets/capa.png assets/avatar.png` retorna vazio).
- [x] 1.2 Adicionar `ASSETS_DIR = PROJECT_ROOT / "assets"` e `resolve_site_asset(filename: str) -> Path | None` em `core/config.py` (priorizando `assets/` com fallback para `site/`), e adicionar testes em `tests/test_config.py` validando prioridade, fallback e retorno `None` (`./venv/bin/pytest tests/test_config.py` passa).

## 2. Estilos centralizados da capa superior

- [x] 2.1 Atualizar `views/theme.py` com banner full-bleed ancorado no topo (`padding-top: 0` e header transparente quando `.st-key-site_cover_banner` está ativo, largura de borda a borda, `height: 200px` desktop / `140px` mobile, `object-fit: cover`, `object-position: top center`, `border-bottom: 1px solid var(--border)` e posicionamento da `stElementToolbar` nativa dentro do canto inferior direito sem cortar em tela cheia), e cobrir essas regras em `tests/test_theme.py` (`./venv/bin/pytest tests/test_theme.py` passa).

## 3. Orquestrador e navegação

- [x] 3.1 Atualizar `streamlitApp.py` para usar `resolve_site_asset("avatar.png")` na sidebar e renderizar a capa (`resolve_site_asset("capa.png")`) dentro de `st.container(key="site_cover_banner")` acima do `option_menu` usando apenas `st.image` (controle discreto de expansão nativo como no avatar), com ocultação automática na leitura dedicada de artigo válido (`?page=blog&post=<slug>`).
- [x] 3.2 Atualizar `tests/test_app_navigation.py` cobrindo exibição da capa nas 4 seções (`inicio`, `blog`, `portfolio`, `contato`) em claro e escuro, omissão na leitura dedicada de artigo e degradação segura quando `resolve_site_asset` retorna `None` (`./venv/bin/pytest tests/test_app_navigation.py tests/test_no_emoji_ui.py` passam).

## 4. Verificação integrada

- [x] 4.1 Executar `./venv/bin/pytest`, `./venv/bin/python scripts/validate_posts.py` e `./venv/bin/python scripts/generate_static_site.py --output-dir /tmp/site_verify` confirmando todos os testes verdes e `assets/` intacto; verificar no app (`./venv/bin/streamlit run streamlitApp.py`) a cobertura completa no topo, recorte ancorado na parte superior e expansão discreta via ícone nativo nos modos claro e escuro.

## Workflow follow-up

- Após aprovação e validação visual, arquivar a change com `openspec-archive-change` para sincronizar as specs principais em `openspec/specs/`.
