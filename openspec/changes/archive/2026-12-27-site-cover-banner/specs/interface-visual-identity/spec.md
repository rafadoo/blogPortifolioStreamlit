# Spec Delta

## ADDED Requirements

### Requirement: Full-bleed top cover presentation
The top site cover banner SHALL span the entire upper width of the main area from the top edge (`padding-top: 0`, transparent header overlay), crop proportionally while keeping the top of the image visible (`object-fit: cover` and `object-position: top center`), use a bottom border via `var(--border)`, position the native fullscreen toolbar inside the banner corner without clipping, and preserve uncropped display in fullscreen mode.

#### Scenario: Styles remain centralized in shared theme module
- **WHEN** `views/theme.py` and `streamlitApp.py` are inspected
- **THEN** all cover styling rules live in `views/theme.py` using CSS variables (`var(--border)`) and no `<style>` tags or hardcoded palette hex values appear in `streamlitApp.py`

#### Scenario: Controls remain emoji-free
- **WHEN** the site cover banner renders
- **THEN** no emoji characters appear in image alt text, labels or surrounding controls
