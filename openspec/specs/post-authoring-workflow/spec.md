# post-authoring-workflow Specification

## Purpose

Provides local, repeatable tooling to draft, validate, and publish Markdown blog posts while keeping Git-versioned Markdown as the single source of truth for content.

## Requirements

### Requirement: Draft scaffolding from a title
The system SHALL create a new draft post file inside the posts directory from a title, using a normalized date-prefixed filename, a frontmatter block with the standard fields and `published: false`, a single H1, and starter sections. It SHALL refuse to overwrite an existing file.

#### Scenario: Creating a draft from an accented title
- **WHEN** an author requests a new draft titled "Soberania Digital: IA e Open Source"
- **THEN** a file named with the current ISO date and the slug `soberania-digital-ia-e-open-source` is created with `published: false` in its frontmatter

#### Scenario: Target file already exists
- **WHEN** a draft with the same resulting filename already exists
- **THEN** the system reports the conflict and leaves the existing file untouched

### Requirement: Deterministic slug normalization
The system SHALL derive slugs from titles by lowercasing, stripping accents, replacing runs of non-alphanumeric characters with a single hyphen, and trimming leading and trailing hyphens.

#### Scenario: Accented and punctuated title
- **WHEN** the title "Análise de Dados: IA & RAG!" is normalized
- **THEN** the resulting slug is "analise-de-dados-ia-rag"

#### Scenario: Title without usable characters
- **WHEN** a title contains no alphanumeric characters after normalization
- **THEN** the system rejects the request with a clear message instead of creating an empty slug

### Requirement: Post collection validation
The system SHALL validate every Markdown file in the posts directory against the frontmatter contract and report all violations with the offending filename, failing the operation when any violation exists.

#### Scenario: Published post missing a summary
- **WHEN** a published post has no `summary` in frontmatter and no body paragraph from which one can be derived
- **THEN** validation reports that file as invalid and exits with a failure status

#### Scenario: Duplicate slug
- **WHEN** two post files resolve to the same slug
- **THEN** validation reports both filenames and fails

#### Scenario: Legacy post without frontmatter
- **WHEN** an older post such as `exemplo.md` has no YAML frontmatter
- **THEN** validation reports it as a legacy file and does not fail solely because of the missing frontmatter

#### Scenario: Draft without a date
- **WHEN** a post has `published: false` and no `date`
- **THEN** validation accepts it, while a published post without a parseable date fails

### Requirement: Draft publication
The system SHALL publish an existing draft identified by slug by setting `published: true` and `date` to the current date, while preserving the article body and all other frontmatter fields.

#### Scenario: Publishing an existing draft
- **WHEN** an author requests publication of a slug whose post exists with `published: false`
- **THEN** its frontmatter is updated to `published: true` with the current ISO date and the article body is unchanged

#### Scenario: Unknown or already published slug
- **WHEN** the requested slug does not exist or the post is already published
- **THEN** the system reports the condition and makes no changes

### Requirement: Validation in the automated test suite
The project's automated test suite SHALL execute the post-collection validation so that an invalid post produces a failing test identifying the offending file.

#### Scenario: Invalid post committed to the repository
- **WHEN** a post with a duplicate slug is present and the automated tests run
- **THEN** the test suite fails with a message naming both conflicting files
