# Spec Delta

## ADDED Requirements

### Requirement: Canonical public site URL
The system SHALL use a single canonical public URL, `https://rafaeldoo.streamlit.app`, in profile configuration, generated share links and published documentation, without conflicting host values.

#### Scenario: Share link for a blog article
- **WHEN** a blog article is shared from the application without a configured static site URL
- **THEN** the generated deep link uses the canonical `rafaeldoo.streamlit.app` host

#### Scenario: Configuration and documentation agreement
- **WHEN** the profile configuration, default configuration and README are inspected
- **THEN** all of them reference the same canonical host `rafaeldoo.streamlit.app`
