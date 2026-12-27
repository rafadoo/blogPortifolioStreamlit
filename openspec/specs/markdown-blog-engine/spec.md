# markdown-blog-engine Specification

## Purpose

Loads, parses, filters, sorts, and renders Markdown technical articles with YAML frontmatter metadata, legacy compatibility, search, and shareable per-article URLs.

## Requirements

### Requirement: Path-independent Markdown post discovery
The system SHALL resolve the `posts/` directory relative to the project root rather than the process current working directory so articles load reliably regardless of launch location.

#### Scenario: Loading posts from non-root working directory
- **WHEN** the application is executed from a directory other than the repository root
- **THEN** the blog engine locates and loads all `.md` files inside the project's `posts/` directory

### Requirement: YAML frontmatter parsing with legacy fallback
The system SHALL parse optional YAML frontmatter (`title`, `date`, `summary`, `tags`, `category`, `published`) from Markdown posts and fall back to extracting the first H1 heading and filename date prefix when frontmatter is absent.

#### Scenario: Post with valid YAML frontmatter
- **WHEN** a Markdown file begins with a YAML frontmatter block containing `title`, `date`, `summary`, and `tags`
- **THEN** the blog engine populates those metadata fields and strips the frontmatter block from the rendered article body

#### Scenario: Legacy post without frontmatter or date prefix
- **WHEN** a Markdown file lacks YAML frontmatter and its filename has no `YYYY-MM-DD-` prefix (such as `exemplo.md`)
- **THEN** the blog engine uses the first H1 heading as title, omits invalid raw filename substrings as publication dates, and renders the article safely

#### Scenario: Draft post exclusion
- **WHEN** a post defines `published: false` in its frontmatter
- **THEN** the blog engine excludes that post from the public blog listing and direct public view

### Requirement: True chronological sorting
The system SHALL sort published blog posts in descending chronological order by parsed publication date, placing undated legacy posts after dated posts rather than sorting lexicographically by filename.

#### Scenario: Dated posts appear before undated legacy posts
- **WHEN** the `posts/` directory contains `2026-02-25-ia-sem-cloud.md` and `exemplo.md`
- **THEN** `2026-02-25-ia-sem-cloud.md` is ordered before `exemplo.md`

### Requirement: Blog search and tag filtering
The system SHALL allow visitors to search articles by text query and filter articles by category or tag.

#### Scenario: Filtering posts by search keyword
- **WHEN** a visitor enters a keyword in the blog search input
- **THEN** only published articles matching the keyword in title, summary, tags, or content remain visible

#### Scenario: Filtering posts by tag
- **WHEN** a visitor selects a specific tag or category filter
- **THEN** only published articles tagged with that selection are displayed

#### Scenario: No matching articles found
- **WHEN** a search query or tag filter matches zero articles
- **THEN** the blog view displays a clear empty-state message prompting the visitor to reset filters

### Requirement: Dedicated article view with deep linking and CTA
The system SHALL support opening a single article in a dedicated reading view identified by `?page=blog&post=<slug>`, without duplicating the H1 heading, showing reading time, shareable links, and a consultation CTA.

#### Scenario: Opening an article via URL slug
- **WHEN** a visitor navigates to `?page=blog&post=<slug>` for a published post
- **THEN** the system renders the full article body with publication metadata, estimated reading time, share links, a back-to-list control, and a consulting CTA

#### Scenario: Unknown article slug fallback
- **WHEN** a visitor navigates to `?page=blog&post=inexistente`
- **THEN** the system displays a friendly notice that the article was not found and shows the blog article index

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
