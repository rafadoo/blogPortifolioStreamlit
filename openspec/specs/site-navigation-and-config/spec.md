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

### Requirement: Site cover banner with fullscreen expansion
The system SHALL render the site cover banner at the very top above the navigation menu across all sections (`inicio`, `blog`, `portfolio`, `contato`), omitting it only during dedicated reading of a valid article (`?page=blog&post=<slug>`), and SHALL expose Streamlit's native discreet fullscreen image control without adding a separate text button below the banner.

#### Scenario: Cover displayed above navigation on main sections
- **WHEN** a visitor opens the home, blog index, portfolio or contact section and a cover asset exists
- **THEN** the cover banner renders above the top navigation menu with its native fullscreen expand control and without errors

#### Scenario: Cover hidden during dedicated article reading
- **WHEN** a visitor opens a valid article via `?page=blog&post=<slug>`
- **THEN** the global site cover banner is omitted so the reading column and article cover remain focused

#### Scenario: Expanding the cover into fullscreen
- **WHEN** a visitor activates the cover's native fullscreen control
- **THEN** the cover image opens uncropped in Streamlit's fullscreen viewer

### Requirement: Versioned site visual assets with safe fallback
The system SHALL resolve permanent site visual assets (`capa.png`, `avatar.png`) from the versioned `assets/` directory first, falling back to `site/` when absent in `assets/`, and rendering cleanly without raising errors when no asset file exists.

#### Scenario: Asset resolved from versioned directory
- **WHEN** an asset exists in both `assets/` and `site/`
- **THEN** the resolver selects the file inside `assets/`

#### Scenario: Fallback to legacy site directory
- **WHEN** an asset exists only inside `site/` and not in `assets/`
- **THEN** the resolver returns the file inside `site/`

#### Scenario: Missing cover asset handled gracefully
- **WHEN** neither `assets/capa.png` nor `site/capa.png` exists
- **THEN** the application omits the cover banner and renders all sections without raising an exception

### Requirement: Scroll to top on route transitions
The system SHALL reset the vertical scroll position of the main reading container to the top whenever a visitor navigates to a different page or detail item (`?page=blog&post=<slug>`, `?page=portfolio&project=<slug>`, or section switches), unless a URL fragment anchor (`#...`) is active, and SHALL preserve the current scroll position during in-page interactions on the same route.

#### Scenario: Navigating from a scrolled list to a post
- **WHEN** a visitor scrolls down on Home or Blog and activates a post card button to open `?page=blog&post=<slug>`
- **THEN** the main scroll container resets to the top (`scrollTop = 0`) so the article opens at its beginning

#### Scenario: Direct navigation with fragment anchor preserved
- **WHEN** a visitor opens a route that includes a URL fragment anchor such as `#secao`
- **THEN** the system does not override the fragment anchor scroll position

#### Scenario: In-page widget interaction preserves scroll
- **WHEN** a visitor changes the blog search query, category filter, tag filter, or theme while remaining on the same route
- **THEN** no route-transition scroll reset is triggered
