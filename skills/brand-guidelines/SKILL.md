---
name: brand-guidelines
description: Apply the Talos website palette and typography to Talos-branded documents, presentations, and interfaces. Use when the user requests Talos branding or an artifact for Talos; preserve another project's existing or explicitly requested identity.
license: Complete terms in LICENSE.txt
---

> Talos adaptation of the Anthropic upstream brand-guidelines skill: brand guidance replaced with verified Talos website tokens. The original license and attribution remain applicable.

# Talos Brand Styling

Use these tokens for Talos-branded work. Do not apply Talos branding to unrelated client work unless requested.

## Source and scope

The palette and typefaces below come from [Talos website styles](https://github.com/apilots/talos-official/blob/87caea9b48dcb2a59b6542935e936b1f6381657e/src/styles.css). They describe that website's visual identity, rather than a claim that every Talos product surface uses the same tokens. When editing an existing Talos surface, prefer its current design system.

## Colors

| Role | Light theme | Dark theme |
| --- | --- | --- |
| Background | `#f5f8fb` | `#090a08` |
| Main text | `#1d3042` | `#f5efe3` |
| Strong text | `#102336` | `#fff6e7` |
| Muted text | `#556b7c` | `#a9a28f` |
| Primary accent | `#2a69b5` | `#c58b4a` |
| Soft accent | `#6f9fcb` | `#e0b36f` |
| Teal accent | `#1f7375` | `#63bda3` |
| Alternate section | `#e7f0f6` | `#12130f` |

Use the primary accent for emphasis and actions, and teal sparingly for secondary emphasis. Soft accents are not body-text colors; verify contrast against the actual background. Preserve semantic status colors when working in an existing application.

## Typography

- **Body and controls**: IBM Plex Sans, with a system sans-serif fallback.
- **Display headings**: Cormorant Garamond, with a serif fallback.
- **Code and technical data**: IBM Plex Mono, with a monospace fallback, when needed.

Use installed fonts for documents and presentations, or load web fonts through the project's existing asset strategy. If a typeface is unavailable, use the fallback and disclose a material visual difference. Do not assume fonts are preinstalled on a Worker.

## Applying the style

Keep spacing, hierarchy, and responsive behavior consistent with the target artifact. Check text contrast, visible keyboard focus for interactive output, and reduced-motion preferences when motion is present.

Retain the original author's license and copyright notices in source files. Talos styling does not imply that Talos authored or endorses an upstream skill or third-party component.

## Talos environment

Run this workflow in the selected Talos Worker workspace using the tools actually available in the session. Return generated file paths and use preview/download capabilities only when supported. Follow the user's requested language and destination. Product: https://talos.love; online client: https://agent.talos.love; documentation: https://docs.talos.love/.
