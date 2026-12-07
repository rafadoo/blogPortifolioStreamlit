# portfolio-showcase Specification

## Purpose

Presents IT engineering projects and consulting case studies from structured data with filtering by service pillar or technology, detailed impact metrics, and deep links.

## Requirements

### Requirement: Structured portfolio data source
The system SHALL load IT portfolio projects and case studies from a structured data file (`data/projects.yaml`) containing slug, title, category, summary, problem, solution, stack, impact, and optional repository or demo links.

#### Scenario: Rendering projects from structured catalog
- **WHEN** a visitor opens the Portfolio view
- **THEN** the system loads and renders the projects defined in `data/projects.yaml` with their category, problem, solution, tech stack, and measurable impact

#### Scenario: Graceful handling of missing or empty catalog
- **WHEN** `data/projects.yaml` is missing or contains no published projects
- **THEN** the Portfolio view displays an informative placeholder message without crashing

### Requirement: Portfolio filtering by pillar and technology
The system SHALL allow visitors to filter portfolio cases by service pillar (e.g., IA & RAG, Automação, ERP, Infraestrutura) or technology tag.

#### Scenario: Filtering portfolio by pillar
- **WHEN** a visitor selects a specific service pillar filter
- **THEN** only portfolio projects belonging to that pillar are shown

### Requirement: Shareable project deep linking and conversion CTA
The system SHALL support linking directly to a portfolio project via `?page=portfolio&project=<slug>` and provide an action to request a similar project.

#### Scenario: Deep link highlights or opens target project
- **WHEN** a visitor opens `?page=portfolio&project=<slug>` for an existing project
- **THEN** the system focuses and displays the full case study details for `<slug>`

#### Scenario: Requesting a similar solution
- **WHEN** a visitor clicks the conversion CTA on a portfolio case
- **THEN** the visitor is directed to schedule a consultation or open the Contact section
