# Spec Delta

## MODIFIED Requirements

### Requirement: Social metadata on generated article pages
Each generated article page SHALL include Open Graph and Twitter card metadata with the article title, description and URL, plus a canonical link to that static page. When the post declares a remote cover, its URL SHALL be used as the image metadata. When the post declares a local cover image, the generator SHALL copy that image into the static output under the article's own directory and emit the copy's absolute static URL as the image metadata.

#### Scenario: Article with a cover
- **WHEN** a published post declares an absolute `cover` URL
- **THEN** its generated page includes that URL as `og:image` and `twitter:image`

#### Scenario: Article without a cover
- **WHEN** a published post has no cover
- **THEN** its generated page still includes title, description, canonical URL and card metadata without a broken image reference

#### Scenario: Article with a local cover image
- **WHEN** a published post declares a local `cover` path resolving to an existing file inside the posts directory
- **THEN** the generated output contains a copy of that image under the article's directory and the page emits its absolute static URL as `og:image` and `twitter:image`

## ADDED Requirements

### Requirement: Cover image on generated article pages
Each generated article page SHALL display the post's cover image at the top of the article body when the post declares a cover: a remote cover SHALL be referenced by its declared URL and a local cover SHALL be referenced by the path of its copy inside the article's static directory. Pages without a cover SHALL NOT render a cover image.

#### Scenario: Article with a remote cover
- **WHEN** a published post declares an absolute `cover` URL
- **THEN** its generated page renders an image at the top of the article body referencing that URL

#### Scenario: Article with a local cover
- **WHEN** a published post declares a local `cover` path resolving to an existing file inside the posts directory
- **THEN** its generated page renders an image at the top of the article body referencing the copied file inside the article's directory

#### Scenario: Article without a cover
- **WHEN** a published post has no cover
- **THEN** its generated page renders no cover image in the article body