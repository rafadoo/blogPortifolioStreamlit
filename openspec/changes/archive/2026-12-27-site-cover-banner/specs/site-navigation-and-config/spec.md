# Spec Delta

## ADDED Requirements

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
