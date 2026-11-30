---
name: web-artifacts-builder
description: Suite of tools for creating elaborate, multi-component HTML deliverables in Talos using modern frontend web technologies (React, Tailwind CSS, shadcn/ui). Use for complex artifacts requiring state management, routing, or shadcn/ui components - not for simple single-file HTML/JSX artifacts.
license: Complete terms in LICENSE.txt
---

> Talos adaptation: host-specific instructions updated from the Anthropic upstream skill; original license and attribution remain applicable.

# Web Artifacts Builder

To build frontend HTML deliverables in the selected Talos Worker workspace, follow these steps:
1. Initialize the frontend repo using `scripts/init-artifact.sh`
2. Develop your artifact by editing the generated code
3. Bundle all code into a single HTML file using `scripts/bundle-artifact.sh`
4. Verify the generated file
5. Share its workspace path and offer a preview when available

**Stack**: React 18 + TypeScript + Vite + Parcel (bundling) + Tailwind CSS + shadcn/ui

## Design & Style Guidelines

VERY IMPORTANT: To avoid what is often referred to as "AI slop", avoid using excessive centered layouts, purple gradients, uniform rounded corners, and Inter font.

## Quick Start

### Step 1: Initialize Project

Run the initialization script to create a new React project:
```bash
bash scripts/init-artifact.sh <project-name>
cd <project-name>
```

This creates a fully configured project with:
- ✅ React + TypeScript (via Vite)
- ✅ Tailwind CSS 3.4.1 with shadcn/ui theming system
- ✅ Path aliases (`@/`) configured
- ✅ 40+ shadcn/ui components pre-installed
- ✅ All Radix UI dependencies included
- ✅ Parcel configured for bundling (via .parcelrc)
- ✅ Node 18+ compatibility (auto-detects and pins Vite version)

### Step 2: Develop Your Artifact

Develop the generated React application using its existing package scripts and components.

### Step 3: Bundle to Single HTML File

To bundle the React app into a single HTML artifact:
```bash
bash scripts/bundle-artifact.sh
```

This creates `bundle.html` - a self-contained artifact with all JavaScript, CSS, and dependencies inlined. Save this file in the selected Worker workspace and return its path in the Talos conversation.

**Requirements**: Your project must have an `index.html` in the root directory.

**What the script does**:
- Installs bundling dependencies (parcel, @parcel/config-default, parcel-resolver-tspaths, html-inline)
- Creates `.parcelrc` config with path alias support
- Builds with Parcel (no source maps)
- Inlines all assets into single HTML using html-inline

### Step 4: Share Artifact with User

Return the generated file path in the Talos conversation. Use a file preview or download capability when it is available in the current client; otherwise provide the path and browser-opening instructions. Check the current client's HTML preview support before promising an inline renderer.

### Verification before delivery

Confirm that bundling succeeded and the output file exists. When browser tools are available, open the result and check its main interaction and layout before delivery. Report any unavailable verification instead of claiming the page was previewed.

## Reference

- **shadcn/ui components**: https://ui.shadcn.com/docs/components
## Talos environment

Run this workflow in the selected Talos Worker workspace using the tools actually available in the session. Return generated file paths and use preview/download capabilities only when supported. Follow the user's requested language and destination. Product: https://talos.love; online client: https://agent.talos.love; documentation: https://docs.talos.love/.
