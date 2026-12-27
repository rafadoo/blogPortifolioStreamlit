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
The shared visual tokens SHALL express a restrained palette: a neutral dark base with a single subdued accent used consistently for links, active states and small details, with legible contrast for text and controls. Highly saturated neon accents SHALL NOT be used.

#### Scenario: Tokens agree with theme configuration
- **WHEN** the shared CSS tokens and the Streamlit theme configuration are inspected together
- **THEN** both use the same neutral base and the same single subdued accent, with no leftover high-saturation accent values

#### Scenario: Legibility preserved
- **WHEN** the application renders on a client browser
- **THEN** body text, links and controls remain legible against the dark base

### Requirement: Colored alerts reserved for system messages
Colored alert boxes (info/success/warning) SHALL be used only for real system feedback — form submission results, empty states and validation warnings. Content and promotional blocks SHALL NOT be wrapped in colored alert boxes; they SHALL use neutral containers or plain text.

#### Scenario: Stack and highlights on the home page
- **WHEN** the home page renders its technology stack and differentials
- **THEN** those blocks appear as neutral containers or plain text, not as colored alert boxes

#### Scenario: Contact form feedback
- **WHEN** a contact form submission produces a result (success, unconfigured backend, rate limit or error)
- **THEN** the result is still displayed with the corresponding colored alert, because it is system feedback