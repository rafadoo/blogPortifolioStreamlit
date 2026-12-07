# lead-capture-and-contact Specification

## Purpose

Provides a validated, spam-resistant native Streamlit contact workflow integrated with `st.secrets` and unified official consulting channels.

## Requirements

### Requirement: Native validated contact form without exposed personal email
The system SHALL render a native Streamlit contact form that validates name, email format, service type, and message length before submission without embedding raw HTML `<form>` tags with `_captcha=false` or plaintext personal email addresses in page HTML.

#### Scenario: Invalid email or empty fields rejected
- **WHEN** a visitor submits the contact form with an invalid email format or blank required fields
- **THEN** the system displays an inline validation error and does not dispatch the message

#### Scenario: No raw FormSubmit HTML form rendered
- **WHEN** the Contact view renders
- **THEN** the page source does not contain an injected `<form action="https://formsubmit.co/...">` element or `_captcha` disabled flag

### Requirement: Secrets-backed message delivery with graceful fallback
The system SHALL dispatch valid contact submissions through a backend endpoint or SMTP settings configured in `st.secrets`, and display clear alternative direct contact channels if secrets are not configured.

#### Scenario: Successful delivery via configured webhook or SMTP secret
- **WHEN** a visitor submits a valid contact inquiry and a delivery secret is configured in `st.secrets`
- **THEN** the system sends the inquiry server-side and shows a confirmation message

#### Scenario: Missing delivery secrets fallback
- **WHEN** a visitor submits a valid contact inquiry in an environment without `st.secrets` delivery credentials
- **THEN** the system informs the visitor cleanly and presents official booking and social channels from the central profile configuration

### Requirement: Session anti-spam cooldown and honeypot protection
The system SHALL enforce a submission cooldown in `st.session_state` and check an anti-bot honeypot guard to prevent automated repeated submissions within the same session.

#### Scenario: Rapid repeated submission blocked
- **WHEN** a visitor submits the contact form again before the session cooldown interval elapses
- **THEN** the system blocks the duplicate submission and informs the visitor to wait before sending another message
