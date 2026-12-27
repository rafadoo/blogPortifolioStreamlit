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
The system SHALL define an explicit theme configuration in `.streamlit/config.toml` using a restrained palette — a neutral dark base with a single subdued accent — so text and controls remain legible regardless of client browser preferences, without high-saturation neon accents.

#### Scenario: Consistent rendering on Streamlit Cloud
- **WHEN** the application starts in a fresh Streamlit Cloud environment
- **THEN** Streamlit loads `.streamlit/config.toml` and renders dark background, secondary container, and primary accent colors consistently across all components

#### Scenario: No high-saturation accent remains
- **WHEN** the theme configuration and shared CSS tokens are inspected
- **THEN** no high-saturation accent (such as the previous neon cyan) appears in either source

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

### Requirement: Canonical public site URL
The system SHALL use a single canonical public URL, `https://rafaeldoo.streamlit.app`, in profile configuration, generated share links and published documentation, without conflicting host values.

#### Scenario: Share link for a blog article
- **WHEN** a blog article is shared from the application without a configured static site URL
- **THEN** the generated deep link uses the canonical `rafaeldoo.streamlit.app` host

#### Scenario: Configuration and documentation agreement
- **WHEN** the profile configuration, default configuration and README are inspected
- **THEN** all of them reference the same canonical host `rafaeldoo.streamlit.app`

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
