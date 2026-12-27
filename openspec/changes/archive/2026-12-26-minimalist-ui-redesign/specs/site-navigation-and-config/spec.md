# Spec Delta

## MODIFIED Requirements

### Requirement: Explicit Streamlit theme configuration
The system SHALL define an explicit theme configuration in `.streamlit/config.toml` using a restrained palette — a neutral dark base with a single subdued accent — so text and controls remain legible regardless of client browser preferences, without high-saturation neon accents.

#### Scenario: Consistent rendering on Streamlit Cloud
- **WHEN** the application starts in a fresh Streamlit Cloud environment
- **THEN** Streamlit loads `.streamlit/config.toml` and renders dark background, secondary container, and primary accent colors consistently across all components

#### Scenario: No high-saturation accent remains
- **WHEN** the theme configuration and shared CSS tokens are inspected
- **THEN** no high-saturation accent (such as the previous neon cyan) appears in either source

## ADDED Requirements

### Requirement: Textual top navigation without icons
The top navigation SHALL present the section labels (Início, Blog, Portfólio, Contato) as plain text without icons, without uppercase text transformation, and SHALL indicate the active section with a subtle visual state, while preserving the existing bidirectional URL query-parameter routing.

#### Scenario: Navigation renders without icons
- **WHEN** the top navigation is displayed on any section
- **THEN** each entry shows only its plain label, with no icon glyphs and no uppercase-only text

#### Scenario: Active section indicated subtly
- **WHEN** the visitor switches between sections
- **THEN** the active entry is distinguished by a subtle state (weight or thin accent underline) rather than a heavy filled background

#### Scenario: Deep links still route correctly
- **WHEN** a visitor opens a deep link such as `/?page=blog&post=<slug>` or `/?page=portfolio&project=<slug>`
- **THEN** the corresponding section opens with its navigation entry active, exactly as before the redesign