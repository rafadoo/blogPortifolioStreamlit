# Spec Delta

## ADDED Requirements

### Requirement: Cover image on the dedicated article view
The dedicated article view SHALL display the post's cover above the title when a cover is declared, accepting both an absolute `http(s)` URL and a resolved local image path, and SHALL omit the cover block entirely when no cover is present.

#### Scenario: Article with a remote or local cover
- **WHEN** a visitor opens the deep link of a published article that declares a cover (remote URL or local image)
- **THEN** the article view renders the cover image above the title, aligned with the reading column, alongside the title, metadata, table of contents and body

#### Scenario: Article without a cover
- **WHEN** a visitor opens the deep link of a published article without a cover
- **THEN** the article view renders the title, metadata, table of contents and body normally, with no cover placeholder or broken image

### Requirement: Scaled reading column on the dedicated article view
The dedicated article view SHALL render the article title, table of contents and body at 1.5× the application's base typography with increased line height inside a centered reading column of approximately 70 characters, while navigation, sidebar, related posts, sharing controls and other views SHALL remain at the existing scale.

#### Scenario: Reading typography and column
- **WHEN** an article body with headings, paragraphs, lists and code blocks is rendered in the dedicated view
- **THEN** its typography and line height are scaled by 1.5× relative to the base scale within a centered column of roughly 70 characters, while the sidebar and navigation keep their original scale