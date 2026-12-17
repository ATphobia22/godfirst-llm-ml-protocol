# WCAG 2.2 audit checklist for any future G1S web UI

**Scope:** Applies when the project ships interactive web pages (registry browser, badge gallery, assessor portal, docs site). The current repository is primarily library + Markdown; badges are static SVG with accessible names.

**Target:** WCAG 2.2 **Level AA** for public UI. This checklist is a project control, not a third-party certification.

## 1. Perceivable
- [ ] Text alternatives for non-text content (`alt`, SVG `<title>`/`<desc>`, `aria-label`)
- [ ] Captions/transcripts if video or audio is introduced
- [ ] Color is not the only means of conveying status
- [ ] Contrast ≥ 4.5:1 normal text; ≥ 3:1 large text and UI components
- [ ] Text resize to 200% without loss of content or functionality
- [ ] No images of text for essential UI copy

## 2. Operable
- [ ] All functionality available from a keyboard
- [ ] Focus order matches reading order; focus visible
- [ ] No keyboard traps
- [ ] Skip link to main content on multi-region pages
- [ ] Adequate touch targets
- [ ] Respect `prefers-reduced-motion`

## 3. Understandable
- [ ] Language of page set (`lang`)
- [ ] Labels and instructions for forms
- [ ] Error identification in text
- [ ] Consistent navigation and identification

## 4. Robust
- [ ] Valid, semantic HTML where possible
- [ ] Name, role, value for custom controls
- [ ] Status messages announced without stealing focus

## G1S-specific
- [ ] Machine-readable `reason_codes` / `control_ids` alongside any visual badge
- [ ] Badge pages state: informational, not ISO/legal seal
- [ ] Registry views work without color-only status
- [ ] Locale switcher does not rely on flag icons alone

## Evidence
Record date, tools (axe, WAVE, manual AT), pages tested, residual issues, and owner. Attach to release notes when a UI ships.
