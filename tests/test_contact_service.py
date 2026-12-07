"""Testes unitários para validação, anti-spam e despacho do serviço de contato."""

from types import SimpleNamespace

from core.contact_service import ContactSubmission, submit_contact


def _valid_submission(**overrides) -> ContactSubmission:
    base = {
        "name": "Maria Silva",
        "email": "maria@empresa.com.br",
        "service": "Consultoria IA / RAG",
        "message": "Precisamos estruturar um sistema RAG local para manuais técnicos.",
        "honeypot": "",
    }
    base.update(overrides)
    return ContactSubmission(**base)


def test_validation_rejects_invalid_email_and_short_fields():
    result, ts = submit_contact(
        _valid_submission(name="A", email="invalido", message="oi"),
        secrets={"CONTACT_WEBHOOK_URL": "https://example.com/hook"},
        now_ts=100.0,
    )

    assert not result.success
    assert result.status == "validation_error"
    assert ts is None


def test_honeypot_blocks_automated_submission():
    result, _ = submit_contact(
        _valid_submission(honeypot="http://spam.example.com"),
        secrets={"CONTACT_WEBHOOK_URL": "https://example.com/hook"},
        now_ts=100.0,
    )

    assert not result.success
    assert result.status == "spam_blocked"


def test_cooldown_blocks_rapid_repeat_submission():
    result, ts = submit_contact(
        _valid_submission(),
        secrets={"CONTACT_WEBHOOK_URL": "https://example.com/hook"},
        last_sent_ts=100.0,
        now_ts=120.0,
        cooldown_seconds=60,
    )

    assert not result.success
    assert result.status == "rate_limited"
    assert "40s" in result.message
    assert ts == 100.0


def test_unconfigured_secrets_returns_graceful_fallback():
    result, ts = submit_contact(_valid_submission(), secrets={}, now_ts=200.0)

    assert not result.success
    assert result.status == "unconfigured"
    assert "Calendly" in result.message
    assert ts is None


def test_webhook_delivery_succeeds_and_records_timestamp():
    captured = {}

    def fake_post(url, json, timeout):
        captured["url"] = url
        captured["json"] = json
        captured["timeout"] = timeout
        return SimpleNamespace(raise_for_status=lambda: None)

    result, ts = submit_contact(
        _valid_submission(),
        secrets={"CONTACT_WEBHOOK_URL": "https://n8n.example.com/webhook/lead"},
        now_ts=500.0,
        http_post=fake_post,
    )

    assert result.success
    assert result.status == "sent"
    assert ts == 500.0
    assert captured["url"] == "https://n8n.example.com/webhook/lead"
    assert captured["json"]["email"] == "maria@empresa.com.br"


def test_smtp_delivery_succeeds_when_webhook_absent():
    sent_messages = []

    class FakeSMTP:
        def __init__(self, host, port, timeout=10):
            self.host = host
            self.port = port

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def starttls(self):
            pass

        def login(self, user, password):
            self.user = user

        def send_message(self, msg):
            sent_messages.append(msg)

    result, ts = submit_contact(
        _valid_submission(),
        secrets={
            "SMTP_HOST": "smtp.example.com",
            "SMTP_PORT": 587,
            "SMTP_USER": "bot@example.com",
            "SMTP_PASSWORD": "secret",
            "SMTP_TO": "destino@example.com",
        },
        now_ts=700.0,
        smtp_factory=FakeSMTP,
    )

    assert result.success
    assert result.status == "sent"
    assert ts == 700.0
    assert len(sent_messages) == 1
    assert sent_messages[0]["To"] == "destino@example.com"
