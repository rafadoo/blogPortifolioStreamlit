"""Definição única de estilos compartilhados pelo orquestrador e pelas views."""

from __future__ import annotations

GLOBAL_CSS = """
<style>
    .block-container {
        padding-top: 4rem !important;
        padding-bottom: 1rem;
        padding-left: 5rem;
        padding-right: 5rem;
    }

    header[data-testid="stHeader"] {
        background: rgba(0, 0, 0, 0);
        height: 3rem;
    }

    button[kind="header"] {
        background-color: transparent;
        color: #60a5fa !important;
    }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    .nav-link {
        padding: 8px 20px !important;
    }

    .blog-cover-fallback {
        display: flex;
        align-items: center;
        justify-content: center;
        min-height: 140px;
        border-radius: 8px;
        border: 1px solid #30363d;
        background: #161b22;
        color: #8b949e;
        font-size: 0.95rem;
        margin-bottom: 0.75rem;
    }

    .blog-toc {
        border-left: 2px solid #30363d;
        background: rgba(255, 255, 255, 0.02);
        border-radius: 4px;
        padding: 0.75rem 1rem;
        margin: 0.5rem 0 1.25rem 0;
    }

    .blog-toc ul {
        list-style: none;
        padding-left: 0;
        margin: 0.5rem 0 0 0;
    }

    .blog-toc-item { margin: 0.25rem 0; }
    .blog-toc-level-3 { margin-left: 1.25rem; }
    .blog-toc a { color: #60a5fa; text-decoration: none; }
    .blog-toc a:hover { text-decoration: underline; }

    .blog-anchor {
        display: block;
        scroll-margin-top: 5rem;
        height: 0;
        visibility: hidden;
    }

    .blog-copy-button {
        background: transparent;
        color: #e6edf3;
        border: 1px solid #30363d;
        border-radius: 6px;
        padding: 0.35rem 0.9rem;
        cursor: pointer;
        font-size: 0.9rem;
    }

    .blog-copy-button:hover {
        color: #60a5fa;
        border-color: #60a5fa;
    }

    .st-key-contact_hp_website {
        position: absolute !important;
        left: -9999px !important;
        width: 1px !important;
        height: 1px !important;
        overflow: hidden !important;
    }

    @media (max-width: 768px) {
        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }
    }
</style>
"""


ARTICLE_CSS = """
<style>
    .st-key-article_reading {
        --article-scale: 1.5;
        max-width: 70ch;
        margin-inline: auto;
    }

    .st-key-article_reading [data-testid="stMarkdownContainer"] h1 {
        font-size: calc(2.25rem * var(--article-scale)) !important;
    }

    .st-key-article_reading [data-testid="stMarkdownContainer"] h2 {
        font-size: calc(1.5rem * var(--article-scale)) !important;
    }

    .st-key-article_reading [data-testid="stMarkdownContainer"] h3 {
        font-size: calc(1.25rem * var(--article-scale)) !important;
    }

    .st-key-article_reading [data-testid="stMarkdownContainer"] p,
    .st-key-article_reading [data-testid="stMarkdownContainer"] li {
        font-size: calc(1rem * var(--article-scale)) !important;
        line-height: 1.65;
    }

    .st-key-article_reading [data-testid="stMarkdownContainer"] code,
    .st-key-article_reading [data-testid="stCodeBlock"] {
        font-size: calc(0.9rem * var(--article-scale)) !important;
    }

    .st-key-article_reading .blog-toc li {
        font-size: 0.95rem !important;
        line-height: 1.4;
    }

    .st-key-article_reading [data-testid="stCaptionContainer"] p {
        font-size: 0.875rem !important;
    }
</style>
"""