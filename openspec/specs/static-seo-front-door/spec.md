# static-seo-front-door Specification

## Purpose

Publishes a generated static front door for blog articles so search engines and social networks can read article metadata, while readers continue into the interactive Streamlit Cloud application.

## Requirements

### Requirement: Static article pages generated from posts
The system SHALL generate an index page and one static article page per published post from the same Markdown files used by the application, excluding drafts and removing stale generated pages on each regeneration.

#### Scenario: Publishing a new post
- **WHEN** a new post with `published: true` is added and generation runs
- **THEN** a corresponding static article page and an entry in the index are created

#### Scenario: Draft and removed posts
- **WHEN** a post has `published: false` or its Markdown file is removed
- **THEN** no static page is generated for it and any previously generated page for it is removed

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

### Requirement: RSS feed
The system SHALL generate an RSS feed listing published posts with title, summary, publication date and the URL of the corresponding static article page.

#### Scenario: Feed contents
- **WHEN** generation runs with published posts available
- **THEN** the feed contains one item per published post with its title, summary, date and static URL

#### Scenario: Drafts excluded from the feed
- **WHEN** a post has `published: false`
- **THEN** it does not appear in the generated feed

### Requirement: Relative links in generated pages
Generated pages SHALL reference their assets and sibling pages with relative paths so that the site works when published under a GitHub Pages repository subpath.

#### Scenario: Site served from a repository subpath
- **WHEN** the static site is served from `https://<owner>.github.io/<repository>/`
- **THEN** the index, article links and assets resolve correctly without 404 errors

### Requirement: Automated static site deployment
A repository workflow SHALL regenerate and deploy the static site on every push to the main branch and on manual trigger, without modifying the Streamlit Cloud deployment.

#### Scenario: Push to the main branch
- **WHEN** changes are pushed to the main branch
- **THEN** the workflow regenerates the site and deploys it to GitHub Pages

#### Scenario: Generator failure
- **WHEN** generation fails
- **THEN** the workflow reports the failure without changing the deployed Streamlit application

### Requirement: Social share links use the front door when configured
The application SHALL use the static article URL for social share links when a static site base URL is configured, and otherwise SHALL keep the canonical application deep link.

#### Scenario: Static site base URL configured
- **WHEN** a static site base URL is available in configuration
- **THEN** the article's LinkedIn and WhatsApp share links point to its static page URL

#### Scenario: No static site base URL configured
- **WHEN** no static site base URL is available
- **THEN** share links keep using the canonical application deep link with `page=blog` and `post=<slug>`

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
