# blog-editorial-presentation Specification

## Purpose

Defines how the blog and home page present articles to readers: reusable post cards, featured placement, an in-article table of contents, related and adjacent articles, and a consistent visual language across views.

## Requirements

### Requirement: Reusable post card presentation
The system SHALL render post cards on the home page and in the blog index with the same information: title, summary, publication date, estimated reading time, category and tags. When a cover is provided the card SHALL display it; otherwise a neutral fallback SHALL be used. Card metadata (date, reading time, category) SHALL be presented as plain text separated by middle dots, without emoji characters.

#### Scenario: Card with a cover image
- **WHEN** a published post declares a `cover` URL
- **THEN** its card displays that image together with title, summary, date, reading time, category and tags

#### Scenario: Card without a cover image
- **WHEN** a published post has no `cover` metadata
- **THEN** its card is still rendered with all other information and a neutral visual fallback instead of a broken image

#### Scenario: Emoji-free card metadata
- **WHEN** a post card renders its date, reading time and category
- **THEN** the metadata appears as plain text separated by `·` with no emoji glyphs

### Requirement: Latest articles on the home page
The home view SHALL display up to three of the most recently published posts as cards followed by a link to the complete blog, and SHALL omit this block when no published posts exist.

#### Scenario: Home with more than three published posts
- **WHEN** four or more published posts exist
- **THEN** the home view shows exactly the three most recent ones and a link that opens the full blog

#### Scenario: Home without published posts
- **WHEN** there are no published posts
- **THEN** the home view renders without the recent-articles block and without errors

### Requirement: Featured posts pinned in the blog index
The blog index SHALL place posts marked `featured: true` before the remaining published posts and identify them with a discreet textual badge reading "Destaque" without emoji, while keeping featured posts in chronological order relative to each other.

#### Scenario: One featured post among recent posts
- **WHEN** an older post is marked `featured: true` and newer posts are not
- **THEN** the featured post appears first in the index with the textual "Destaque" badge and the remaining posts follow in descending date order

#### Scenario: No featured posts
- **WHEN** no post is marked as featured
- **THEN** the index keeps the existing chronological order and shows no badges

### Requirement: In-article table of contents
The dedicated article view SHALL present a table of contents generated from the article's H2 and H3 headings, with entries that navigate to the matching section of the rendered article.

#### Scenario: Article with several sections
- **WHEN** an article contains three H2 headings and one H3 heading
- **THEN** the table of contents lists the four headings in document order and each entry jumps to its section

#### Scenario: Article without subheadings
- **WHEN** an article has no H2 or H3 headings
- **THEN** no table of contents is displayed

### Requirement: Related and adjacent article navigation
The dedicated article view SHALL display related posts chosen from shared tags and matching category, plus links to the chronologically previous and next published posts.

#### Scenario: Related posts by shared tags
- **WHEN** another published post shares two tags with the article being read
- **THEN** that post appears in the related-posts section

#### Scenario: Few or no related posts
- **WHEN** fewer than three related posts match
- **THEN** the section is filled with the most recent other published posts, excluding the current article

#### Scenario: Boundary articles in chronological order
- **WHEN** the oldest published article is being read
- **THEN** no previous-article link is offered, while the next-article link remains available

### Requirement: Article-specific browser title
When a published article is opened through `?page=blog&post=<slug>`, the browser page title SHALL include that article's title; otherwise the configured default site title SHALL be used.

#### Scenario: Valid article slug
- **WHEN** a visitor opens the deep link of a published article
- **THEN** the browser tab title contains the article title

#### Scenario: Invalid article slug
- **WHEN** a visitor opens a deep link with an unknown slug
- **THEN** the browser tab title remains the configured default site title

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

### Requirement: Dedicated article opens at the top of the page
The dedicated article view (`?page=blog&post=<slug>`) SHALL load positioned at the top of the page regardless of whether the visitor arrived from a scrolled post card, related-post card, adjacent-article button, or direct URL, without browser scroll-anchoring jumping toward the bottom while article media and embedded controls render.

#### Scenario: Opening an article from related or adjacent navigation
- **WHEN** a visitor reaches the bottom of an article and clicks a card in "Continue lendo" or an adjacent previous/next article button
- **THEN** the newly opened article loads positioned at the top of the page

#### Scenario: Direct deep link opens at the top without late jump
- **WHEN** a visitor opens `?page=blog&post=<slug>` directly without a hash fragment while images and the share-link component load
- **THEN** the viewport remains at the top of the article instead of jumping to the bottom

#### Scenario: Internal table-of-contents anchors continue working
- **WHEN** a visitor reading an article clicks an item in the table of contents (`#secao`)
- **THEN** the page scrolls smoothly or directly to the matching section heading without snapping back to the top
