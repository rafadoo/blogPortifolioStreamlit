# Spec Delta

## MODIFIED Requirements

### Requirement: Explicit Streamlit theme configuration
The system SHALL define an explicit theme configuration in `.streamlit/config.toml` as the initial/fallback palette — aligned with the default light palette (`base = "light"` with warm neutral background and single subdued accent) — so text and controls remain legible before any runtime selection, without high-saturation neon accents.

#### Scenario: Consistent rendering on Streamlit Cloud
- **WHEN** the application starts in a fresh Streamlit Cloud environment
- **THEN** Streamlit loads `.streamlit/config.toml` and renders the light background, secondary container, and primary accent colors consistently across all components

#### Scenario: No high-saturation accent remains
- **WHEN** the theme configuration and shared CSS tokens are inspected
- **THEN** no high-saturation accent (such as the previous neon cyan) appears in either source

#### Scenario: Runtime palette overrides the initial configuration
- **WHEN** a visitor selects the dark theme in the running application
- **THEN** the CSS tokens override the initial light configuration for that session without changing `.streamlit/config.toml`

## ADDED Requirements

### Requirement: Runtime light and dark theme selection
The system SHALL let visitors switch between light and dark themes at runtime through a textual control, persisting the choice in session state and in the `theme` URL query parameter, defaulting to the centrally configured theme when no choice exists and falling back safely for invalid values.

#### Scenario: Default theme on first visit
- **WHEN** a visitor opens the application without a `theme` query parameter or prior session choice
- **THEN** the centrally configured default theme is applied (light by default)

#### Scenario: Selecting and sharing the dark theme
- **WHEN** a visitor selects "Escuro" and opens the resulting URL in another session
- **THEN** the dark palette is applied there too, including surface, text, borders, controls, alerts and navigation

#### Scenario: Invalid or unknown theme value
- **WHEN** a visitor opens the application with `?theme=desconhecido`
- **THEN** the system falls back to the configured default theme without errors