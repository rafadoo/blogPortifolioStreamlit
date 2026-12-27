# Spec Delta

## ADDED Requirements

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
