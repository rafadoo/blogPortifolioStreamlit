"""View da página de contato com formulário nativo validado e canais oficiais."""

from __future__ import annotations

from typing import Any, Mapping
import streamlit as st

from core.config import SiteProfile, load_profile, read_secrets_safely
from core.contact_service import (
    SERVICE_OPTIONS,
    ContactSubmission,
    submit_contact,
)


def _get_secrets() -> Mapping[str, Any]:
    return read_secrets_safely(st.secrets)


def render(profile: SiteProfile | None = None) -> None:
    """Renderiza formulário de contato nativo e canais oficiais de atendimento."""
    prof = profile or load_profile(secrets=_get_secrets())

    st.title("✉️ Vamos construir algo juntos?")
    st.write(
        "Seja para uma consultoria técnica, deploy de infraestrutura ou automação com IA, "
        "estou à disposição para ajudar seu negócio a escalar."
    )

    st.markdown(
        """
        <style>
            .st-key-contact_hp_website {
                position: absolute !important;
                left: -9999px !important;
                width: 1px !important;
                height: 1px !important;
                overflow: hidden !important;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    col_form, col_info = st.columns([1.5, 1], gap="large")

    with col_form:
        st.markdown("### Envie uma mensagem")
        with st.form("contact_form", clear_on_submit=False):
            name = st.text_input(
                "Nome completo",
                placeholder="Seu nome completo",
                key="contact_name",
            )
            email = st.text_input(
                "E-mail",
                placeholder="Seu melhor e-mail",
                key="contact_email",
            )
            service = st.selectbox(
                "Assunto / Serviço",
                options=SERVICE_OPTIONS,
                key="contact_service",
            )
            message = st.text_area(
                "Mensagem",
                placeholder="Como posso ajudar o seu projeto?",
                height=150,
                key="contact_message",
            )
            honeypot = st.text_input(
                "Website",
                key="contact_hp_website",
                autocomplete="off",
            )
            submitted = st.form_submit_button(
                "Enviar Proposta",
                type="primary",
                use_container_width=True,
            )

        if submitted:
            submission = ContactSubmission(
                name=name,
                email=email,
                service=service,
                message=message,
                honeypot=honeypot,
            )
            last_sent_ts = st.session_state.get("contact_last_sent_ts")
            result, updated_ts = submit_contact(
                submission=submission,
                secrets=_get_secrets(),
                last_sent_ts=last_sent_ts,
            )
            if updated_ts is not None:
                st.session_state["contact_last_sent_ts"] = updated_ts

            if result.success:
                st.success(result.message)
            elif result.status == "unconfigured":
                st.info(result.message)
            elif result.status == "rate_limited":
                st.warning(result.message)
            else:
                st.error(result.message)

    with col_info:
        st.markdown("### Canais Oficiais")
        st.write("Prefere uma conversa direta?")

        st.link_button(
            "🤝 Agendar Reunião (Calendly)",
            prof.calendly_url,
            use_container_width=True,
        )
        if prof.linkedin_url:
            st.link_button(
                "🔗 Conectar no LinkedIn",
                prof.linkedin_url,
                use_container_width=True,
            )
        st.link_button(
            "💻 Portfólio no GitHub",
            prof.github_url,
            use_container_width=True,
        )

        st.divider()

        st.markdown("### 🕒 Horário de Atendimento")
        for hour_item in prof.office_hours:
            st.caption(hour_item)

    st.divider()
    st.info(
        "💡 **Dica de Negócio:** Se você busca uma automação específica ou integração com ERP, "
        "mencione as ferramentas que já utiliza para agilizarmos o diagnóstico."
    )
