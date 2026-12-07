# site-navigation-and-config Specification

## Purpose

Provides centralized brand identity, consistent Streamlit Cloud theming, and bidirectional URL query-parameter routing across all application sections.

## Requirements

### Requirement: Centralized site and profile configuration
The system SHALL load author identity, bio, social links, booking URL, avatar URL, and page metadata from a single centralized configuration source instead of duplicating values across views.

#### Scenario: Author links rendered consistently across views
- **WHEN** the application renders the sidebar, home view, portfolio view, and contact view
- **THEN** all views display the same authoritative GitHub, LinkedIn, Calendly, and avatar URLs from the central configuration

#### Scenario: Page icon is configured
- **WHEN** the application initializes the Streamlit page configuration
- **THEN** the page title and a non-empty page icon are applied without relying on placeholder comments

### Requirement: Explicit Streamlit theme configuration
The system SHALL define an explicit theme configuration in `.streamlit/config.toml` compatible with the application's dark accent palette so text and controls remain legible regardless of client browser preferences.

#### Scenario: Consistent rendering on Streamlit Cloud
- **WHEN** the application starts in a fresh Streamlit Cloud environment
- **THEN** Streamlit loads `.streamlit/config.toml` and renders dark background, secondary container, and primary accent colors consistently across all components

### Requirement: Bidirectional URL query-parameter routing
The system SHALL synchronize the active navigation section and selected item identifiers (`post`, `project`) with URL query parameters so visitors can open and share direct links to any section or item.

#### Scenario: Direct navigation via query parameter
- **WHEN** a visitor accesses the application URL with `?page=blog`
- **THEN** the application selects and renders the Blog view on initial load

#### Scenario: Invalid page query parameter fallback
- **WHEN** a visitor accesses the application URL with an unrecognized `page` query parameter
- **THEN** the application falls back cleanly to the Home view without raising an unhandled exception

#### Scenario: Updating URL on user navigation
- **WHEN** a visitor switches sections via the navigation menu
- **THEN** the application updates the URL `page` query parameter to reflect the active section

### Requirement: Truthful sidebar professional status
The system SHALL display factual consulting availability and core specialization indicators in the sidebar instead of hardcoded simulated server telemetry metrics.

#### Scenario: Sidebar displays real consulting highlights
- **WHEN** the sidebar is rendered on any page
- **THEN** the sidebar shows author profile, consulting call-to-action, and factual specialization or availability information without fabricated live container counts

### Requirement: Dead legacy view removal
The system SHALL remove unused duplicate view modules (`views/portifolio.py`) so only active routed modules remain in the codebase.

#### Scenario: Only active views exist in the views directory
- **WHEN** inspecting the `views` package
- **THEN** `views/portifolio.py` does not exist and all routed pages map to active view modules
