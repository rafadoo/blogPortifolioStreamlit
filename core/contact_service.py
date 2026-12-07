"""Serviço de validação, proteção anti-spam e envio de mensagens de contato."""

from __future__ import annotations

from dataclasses import dataclass
from email.message import EmailMessage
import logging
import re
import smtplib
import time
from typing import Any, Callable, Mapping
import requests

logger = logging.getLogger(__name__)

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

SERVICE_OPTIONS: tuple[str, ...] = (
    "Consultoria IA / RAG",
    "Automação de Workflows (n8n)",
    "Infraestrutura Docker / Linux",
    "Implementação Odoo ERP",
    "Consultoria para soluções tecnológicas em geral",
    "Outros Assuntos",
)


@dataclass(frozen=True)
class ContactSubmission:
    """Dados submetidos pelo formulário de contato."""

    name: str
    email: str
    service: str
    message: str
    honeypot: str = ""


@dataclass(frozen=True)
class ContactResult:
    """Resultado do processamento da solicitação de contato."""

    success: bool
    status: str
    message: str


def validate_submission(submission: ContactSubmission) -> list[str]:
    """Valida os campos obrigatórios do formulário."""
    errors: list[str] = []
    if len(submission.name.strip()) < 2:
        errors.append("Informe seu nome completo (mínimo de 2 caracteres).")
    if not _EMAIL_RE.match(submission.email.strip()):
        errors.append("Informe um endereço de e-mail válido.")
    if not submission.service.strip():
        errors.append("Selecione o assunto ou serviço de interesse.")
    msg_len = len(submission.message.strip())
    if msg_len < 10:
        errors.append("Descreva sua necessidade com pelo menos 10 caracteres.")
    elif msg_len > 4000:
        errors.append("A mensagem excede o limite máximo de 4000 caracteres.")
    return errors


def check_cooldown(
    last_sent_ts: float | None,
    now_ts: float,
    cooldown_seconds: int = 60,
) -> int:
    """Retorna quantos segundos restam de cooldown, ou 0 se permitido."""
    if last_sent_ts is None:
        return 0
    elapsed = now_ts - last_sent_ts
    if elapsed < cooldown_seconds:
        return max(1, int(cooldown_seconds - elapsed))
    return 0


def _send_via_webhook(
    webhook_url: str,
    submission: ContactSubmission,
    http_post: Callable[..., Any],
) -> None:
    payload = {
        "name": submission.name.strip(),
        "email": submission.email.strip(),
        "service": submission.service.strip(),
        "message": submission.message.strip(),
        "source": "blogPortifolioStreamlit",
    }
    response = http_post(webhook_url, json=payload, timeout=10)
    response.raise_for_status()


def _send_via_smtp(
    secrets: Mapping[str, Any],
    submission: ContactSubmission,
    smtp_factory: Callable[..., Any],
) -> None:
    host = str(secrets["SMTP_HOST"])
    port = int(secrets.get("SMTP_PORT", 587))
    user = str(secrets["SMTP_USER"])
    password = str(secrets["SMTP_PASSWORD"])
    sender = str(secrets.get("SMTP_FROM") or user)
    recipient = str(secrets["SMTP_TO"])

    email_msg = EmailMessage()
    email_msg["Subject"] = f"[Portfólio] {submission.service.strip()} - {submission.name.strip()}"
    email_msg["From"] = sender
    email_msg["To"] = recipient
    email_msg["Reply-To"] = submission.email.strip()
    email_msg.set_content(
        f"Nome: {submission.name.strip()}\n"
        f"E-mail: {submission.email.strip()}\n"
        f"Serviço: {submission.service.strip()}\n\n"
        f"Mensagem:\n{submission.message.strip()}\n"
    )

    with smtp_factory(host, port, timeout=10) as server:
        server.starttls()
        server.login(user, password)
        server.send_message(email_msg)


def submit_contact(
    submission: ContactSubmission,
    secrets: Mapping[str, Any] | None = None,
    last_sent_ts: float | None = None,
    now_ts: float | None = None,
    cooldown_seconds: int = 60,
    http_post: Callable[..., Any] | None = None,
    smtp_factory: Callable[..., Any] | None = None,
) -> tuple[ContactResult, float | None]:
    """Processa validação, proteção anti-spam e despacho via st.secrets."""
    current_ts = time.time() if now_ts is None else now_ts
    post_fn = http_post or requests.post
    smtp_cls = smtp_factory or smtplib.SMTP

    if submission.honeypot.strip():
        return (
            ContactResult(
                success=False,
                status="spam_blocked",
                message="Envio bloqueado pela verificação anti-spam.",
            ),
            last_sent_ts,
        )

    remaining = check_cooldown(last_sent_ts, current_ts, cooldown_seconds)
    if remaining > 0:
        return (
            ContactResult(
                success=False,
                status="rate_limited",
                message=f"Aguarde {remaining}s antes de enviar outra mensagem.",
            ),
            last_sent_ts,
        )

    errors = validate_submission(submission)
    if errors:
        return (
            ContactResult(
                success=False,
                status="validation_error",
                message=" ".join(errors),
            ),
            last_sent_ts,
        )

    cfg = secrets or {}
    webhook_url = str(cfg.get("CONTACT_WEBHOOK_URL") or "").strip()
    smtp_ready = all(
        str(cfg.get(k) or "").strip()
        for k in ("SMTP_HOST", "SMTP_USER", "SMTP_PASSWORD", "SMTP_TO")
    )

    if not webhook_url and not smtp_ready:
        return (
            ContactResult(
                success=False,
                status="unconfigured",
                message=(
                    "O envio direto pelo formulário ainda não está configurado neste ambiente. "
                    "Utilize os canais oficiais ao lado (Calendly ou GitHub) para contato imediato."
                ),
            ),
            last_sent_ts,
        )

    try:
        if webhook_url:
            _send_via_webhook(webhook_url, submission, post_fn)
        else:
            _send_via_smtp(cfg, submission, smtp_cls)
    except Exception as exc:
        logger.exception("Falha ao enviar solicitação de contato: %s", exc)
        return (
            ContactResult(
                success=False,
                status="delivery_error",
                message=(
                    "Não foi possível concluir o envio no momento. "
                    "Por favor, utilize o agendamento via Calendly ao lado."
                ),
            ),
            last_sent_ts,
        )

    return (
        ContactResult(
            success=True,
            status="sent",
            message="Mensagem enviada com sucesso! Retornarei em breve.",
        ),
        current_ts,
    )
