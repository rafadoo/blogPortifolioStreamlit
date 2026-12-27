# Spec Delta

## MODIFIED Requirements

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

### Requirement: Featured posts pinned in the blog index
The blog index SHALL place posts marked `featured: true` before the remaining published posts and identify them with a discreet textual badge reading "Destaque" without emoji, while keeping featured posts in chronological order relative to each other.

#### Scenario: One featured post among recent posts
- **WHEN** an older post is marked `featured: true` and newer posts are not
- **THEN** the featured post appears first in the index with the textual "Destaque" badge and the remaining posts follow in descending date order

#### Scenario: No featured posts
- **WHEN** no post is marked as featured
- **THEN** the index keeps the existing chronological order and shows no badges