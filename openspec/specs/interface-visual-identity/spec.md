# interface-visual-identity Specification

## Purpose

Defines the application's minimalist visual language: emoji-free interface surfaces, a restrained single-accent palette expressed through shared tokens, and disciplined use of colored alerts so the portfolio reads as a professional product rather than a demo dashboard.

## Requirements

### Requirement: Emoji-free interface surfaces
All user-facing text rendered by the application — page titles, section headings, buttons, link buttons, sidebar labels, post-card metadata, featured badges, captions, cover fallbacks and the browser tab icon — SHALL be free of emoji characters. Article bodies authored in Markdown are out of scope and SHALL render as written.

#### Scenario: Visiting every section
- **WHEN** a visitor navigates through the home, blog, portfolio and contact sections
- **THEN** no emoji appears in any title, button, sidebar label, card metadata or caption rendered by the application

#### Scenario: Browser tab icon
- **WHEN** the application loads in a browser tab
- **THEN** the tab icon is not an emoji (the configured icon is empty or a neutral asset)

#### Scenario: Author-authored article content
- **WHEN** a published article's Markdown body contains emoji characters written by the author
- **THEN** the article body renders those characters unchanged, because article content is author-owned

### Requirement: Restrained single-accent palette
The shared visual tokens SHALL express a restrained palette in both available modes — a neutral dark or light base with a single subdued accent used consistently for links, active states and small details — with legible contrast for text and controls. Highly saturated neon accents SHALL NOT be used.

#### Scenario: Tokens agree with theme configuration
- **WHEN** the shared CSS tokens and the Streamlit theme configuration are inspected together
- **THEN** both use the same neutral base and the same single subdued accent for the active mode, with no leftover high-saturation accent values

#### Scenario: Legibility preserved
- **WHEN** the application renders on a client browser in either dark or light mode
- **THEN** body text, links and controls remain legible against the active base

#### Scenario: Native controls follow the active palette
- **WHEN** the light mode is active and native Streamlit controls or alerts are displayed
- **THEN** their backgrounds, borders and text follow the light palette rather than remaining styled for the dark base

### Requirement: Colored alerts reserved for system messages
Colored alert boxes (info/success/warning) SHALL be used only for real system feedback — form submission results, empty states and validation warnings. Content and promotional blocks SHALL NOT be wrapped in colored alert boxes; they SHALL use neutral containers or plain text.

#### Scenario: Stack and highlights on the home page
- **WHEN** the home page renders its technology stack and differentials
- **THEN** those blocks appear as neutral containers or plain text, not as colored alert boxes

#### Scenario: Contact form feedback
- **WHEN** a contact form submission produces a result (success, unconfigured backend, rate limit or error)
- **THEN** the result is still displayed with the corresponding colored alert, because it is system feedback

### Requirement: Full-bleed top cover presentation
The top site cover banner SHALL span the entire upper width of the main area from the top edge (`padding-top: 0`, transparent header overlay), crop proportionally while keeping the top of the image visible (`object-fit: cover` and `object-position: top center`), use a bottom border via `var(--border)`, position the native fullscreen toolbar inside the banner corner without clipping, and preserve uncropped display in fullscreen mode.

#### Scenario: Styles remain centralized in shared theme module
- **WHEN** `views/theme.py` and `streamlitApp.py` are inspected
- **THEN** all cover styling rules live in `views/theme.py` using CSS variables (`var(--border)`) and no `<style>` tags or hardcoded palette hex values appear in `streamlitApp.py`

#### Scenario: Controls remain emoji-free
- **WHEN** the site cover banner renders
- **THEN** no emoji characters appear in image alt text, labels or surrounding controls