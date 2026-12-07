"""Testes unitários para a configuração centralizada."""

from pathlib import Path

from core.config import PROJECT_ROOT, load_profile


def test_load_profile_reads_official_github_and_non_empty_icon():
    profile = load_profile()

    assert profile.name == "Rafael do Ó"
    assert profile.github_url == "https://github.com/rafadoo"
    assert profile.page_icon != ""
    assert profile.avatar_url.endswith("&v=4")
    assert "seu-usuario" not in profile.linkedin_url


def test_load_profile_supports_fallback_when_file_missing(tmp_path: Path):
    missing = tmp_path / "missing.yaml"
    profile = load_profile(profile_path=missing)

    assert profile.github_url == "https://github.com/rafadoo"
    assert profile.page_icon == "🚀"
    assert len(profile.consulting_highlights) > 0


def test_load_profile_applies_secret_overrides(tmp_path: Path):
    custom_yaml = tmp_path / "profile.yaml"
    custom_yaml.write_text('name: "Autor Teste"\npage_icon: ""\n', encoding="utf-8")

    profile = load_profile(
        profile_path=custom_yaml,
        secrets={
            "SITE_URL": "https://meusite.example.com/",
            "LINKEDIN_URL": "https://linkedin.com/in/rafael-teste",
        },
    )

    assert profile.name == "Autor Teste"
    assert profile.page_icon == "🚀"
    assert profile.site_url == "https://meusite.example.com"
    assert profile.linkedin_url == "https://linkedin.com/in/rafael-teste"
    assert PROJECT_ROOT.exists()
