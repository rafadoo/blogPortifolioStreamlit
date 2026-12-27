# Spec Delta

## MODIFIED Requirements

### Requirement: Restrained single-accent palette
The shared visual tokens SHALL express a restrained palette in both available modes — a neutral dark or light base with a single subdued accent used consistently for links, active states and small details — with legible contrast for text and controls. Highly saturated neon accents SHALL NOT be used.

#### Scenario: Tokens agree with theme configuration
- **WHEN** the shared CSS tokens and the Streamlit theme configuration are inspected together
- **THEN** both use the same neutral base and the same single subdued accent for the active mode, with no leftover high-saturation accent values

#### Scenario: Legibility preserved
- **WHEN** the application renders on a client browser in either dark or light mode
- **THEN** body text, links and controls remain legible against the active base

#### Scenario: Native controls follow the active palette
- **WHEN** the light mode is active and native Streamlit controls or alerts are displayed
- **THEN** their backgrounds, borders and text follow the light palette rather than remaining styled for the dark base