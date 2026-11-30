# Talos Catalog Adaptation

## Sources and authorship

The inherited catalog comes from `anthropics/skills` at revision `57546260929473d4e0d1c1bb75297be2fdfa1949`. The Gemini skills originate from `google-gemini/demolab` at revision `6a5e364114af46a31afd64f833a41e3d83271da6`. Talos's first import was merged as `83d09c4abca6fb75ee775ac03c564652f3d4547f`.

This revision adapts every skill entrypoint to the selected Talos Worker and available session capabilities. Adapted upstream files carry change notices and retain their licenses. Talos's website palette and typography come from `apilots/talos-official` revision `87caea9b48dcb2a59b6542935e936b1f6381657e`, `src/styles.css`; existing Talos product surfaces keep their own design tokens.

## Independent replacements

| Previous content | Current content | Migration |
| --- | --- | --- |
| Claude API/SDK reference bundle | `talos-api`, covering actual Talos clients and contracts | Remove the old skill/plugin installation and install `talos-api` |
| Restricted Word skill and scripts | Independently written `docx` using python-docx/OOXML | Refresh the installed skill; review feature limits |
| Restricted PDF skill and scripts | Independently written `pdf` using pypdf/ReportLab and optional tools | Refresh; provide render/OCR tools when needed |
| Restricted presentation bundle | Independently written `pptx` using python-pptx | Refresh; office rendering remains optional and explicit |
| Restricted spreadsheet bundle | Independently written `xlsx` using openpyxl/CSV | Refresh; formula calculation needs a separate engine |
| Document coauthoring without a per-skill license | Independently written Talos coauthoring workflow with an explicit license | Refresh the installed skill |

The replacement skills contain no copied restricted scripts, templates, or assets. Their author and Apache 2.0 license identify the new work. This changes the current tree, not Git history, and does not retroactively relicense earlier content.

## CLI and workspace behavior

The skill-description evaluator invokes `talos exec --trajectory <new-file> --transcript <new-file> -- <prompt>`. Each query gets an independent temporary Talos home, workspace, and skill root. It reads the caller's model configuration and, when present, copies the Talos environment file into the temporary home with private permissions. The user's configured state, skills, and database are not reused. The configured sandbox policy is retained; no permission-bypass flag is added.

The score measures description-based recommendations from the available catalog, not automatic runtime invocation or task quality. Recommendation queries request strict JSON without executing the underlying task. Before scoring, a separate explicit `$name` loading check requires a token stored only in the skill body and absent from the user prompt. Reports declare `metric: description_recommendation` and record `explicit_loading` separately. Legacy `should_trigger`, `triggers`, and `trigger_rate` fields retain schema compatibility but describe recommendation expectations, counts, and rates. Use `--recommendation-threshold` for new commands.

A provider error, timeout, permission wait, missing export, failed explicit-loading check, or malformed recommendation aborts evaluation rather than becoming a false negative. The optimizer uses the same Talos execution boundary. Models use the `provider:model` syntax listed by `talos models`.

The MCP evaluator uses the caller's existing Talos MCP installation and model configuration, starts a normal new CLI session, and records observed call names and final answers. It does not install plugins, bypass permissions, or directly call a provider SDK. Its session history remains in the caller's Talos home.

The two harnesses require a Talos version supporting the documented export flags. Check `talos exec --help` and configure Talos before running them. Model-backed evaluation uses the selected provider and can incur normal provider charges.

## Product addresses and retained references

Use https://talos.love for the product, https://agent.talos.love for online chats, and https://docs.talos.love/ for documentation. Do not substitute product addresses into dependency documentation, API endpoints, upstream attribution, or license texts.

The compatibility marketplace directory has been removed. Talos scans `skills/<name>/SKILL.md` directly; no repository-wide manifest or collection registration is needed. Each skill now includes native `agents/talos.yaml` metadata with top-level `display_name` and `short_description`, matching the actual Talos skill loader. The skill template provides the same format. Names, author metadata, licenses, and upstream source records remain separate from these display labels.

## Verification boundaries

Runtime instructions and distribution notices have separate roles. Each imported skill's `NOTICE.md` preserves its original author, source repository, immutable revision, and license reference. Native discovery and explicit loading do not inject those files automatically: summaries use catalog metadata, and selected skills load `SKILL.md`. The runtime instruction/resource surfaces are checked for legacy host references; the packaged notices and original licenses are checked separately. This boundary covers this catalog, not unrelated user-installed skills or explicitly requested reads of legal and historical files.

Metadata validation checks structure, not task quality. Document examples verify creation and reopening with open libraries. Rendering, OCR, formula recalculation, macros, tracked changes, and complex layout fidelity need the corresponding tools and task-specific checks. The TypeScript SDK is a Talos source-workspace package in the inspected revision; do not assume an npm release exists.
