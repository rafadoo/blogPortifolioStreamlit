# Spec Delta

## ADDED Requirements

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
