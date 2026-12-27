# Spec Delta

## ADDED Requirements

### Requirement: Optional editorial metadata on posts
The blog engine SHALL read the optional frontmatter fields `featured` (boolean), `cover` (absolute URL) and `updated` (ISO date) and expose them for each post, using safe defaults when the fields are absent or invalid.

#### Scenario: Post with complete editorial metadata
- **WHEN** a post declares `featured: true`, `cover: "https://example.com/cover.png"` and `updated: 2026-03-10`
- **THEN** the loaded post exposes the featured flag, the cover URL and the parsed update date in addition to its existing fields

#### Scenario: Legacy or metadata-free post
- **WHEN** a post has no frontmatter or omits the new fields
- **THEN** the loaded post defaults featured to false, cover to empty and updated date to none, and remains listed normally
