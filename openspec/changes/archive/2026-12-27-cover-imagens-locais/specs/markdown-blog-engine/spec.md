# Spec Delta

## MODIFIED Requirements

### Requirement: Optional editorial metadata on posts
The blog engine SHALL read the optional frontmatter fields `featured` (boolean), `cover` and `updated` (ISO date) and expose them for each post, using safe defaults when the fields are absent or invalid. The `cover` field SHALL accept either an absolute `http(s)` URL or a local image path relative to the posts directory; a local path SHALL only be accepted when it resolves to an existing file inside the posts directory, and paths escaping that directory SHALL be rejected.

#### Scenario: Post with complete editorial metadata
- **WHEN** a post declares `featured: true`, `cover: "https://example.com/cover.png"` and `updated: 2026-03-10`
- **THEN** the loaded post exposes the featured flag, the cover URL and the parsed update date in addition to its existing fields

#### Scenario: Legacy or metadata-free post
- **WHEN** a post has no frontmatter or omits the new fields
- **THEN** the loaded post defaults featured to false, cover to empty and updated date to none, and remains listed normally

#### Scenario: Post with an existing local cover image
- **WHEN** a post declares `cover: "images/capa.png"` and that file exists inside the posts directory
- **THEN** the loaded post exposes the resolved cover pointing to the existing local file

#### Scenario: Post with a missing or escaping local cover
- **WHEN** a post declares a local `cover` path whose file does not exist or that resolves outside the posts directory (e.g. via `../`)
- **THEN** the loaded post falls back to an empty cover, so cards render the neutral fallback instead of a broken image