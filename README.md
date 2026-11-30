# Talos Skills

The official skill catalog maintained by [Talos](https://talos.love). All skills target Talos sessions and the selected Worker environment. They follow the [Agent Skills standard](https://agentskills.io).

- Product and downloads: [talos.love](https://talos.love)
- Online workspace: [agent.talos.love](https://agent.talos.love)
- Documentation: [docs.talos.love](https://docs.talos.love/)
- API/SDK source: [apilots/talos](https://github.com/apilots/talos)

## Install and use

Open **Plugins** in Talos, choose the intended Computer, and inspect a skill before installing it. Select an installed skill from the chat composer's `$` suggestions and describe the task.

Check `talos plugin marketplace list` first. If this repository is not configured, add it, then install individual skills:

```sh
talos plugin marketplace add https://github.com/apilots/skills --reference main
talos plugin skill add deep-research
talos plugin skill add gemini-frontend-design
talos plugin skill add talos-api
talos plugin skill list
```

When names collide, qualify the skill as `name@marketplace` using the source display name or ID from `talos plugin marketplace list`. Availability and execution belong to the selected Worker. See the [Skills guide](https://docs.talos.love/guides/skills/) and [CLI reference](https://docs.talos.love/reference/cli/).

## Catalog and migration

All 19 skills live in [skills](./skills), each with its own `SKILL.md`, `agents/talos.yaml` display metadata, resources, and license. Existing names remain stable except that `claude-api` is replaced by [talos-api](./skills/talos-api), which covers Talos APIs and Rust/TypeScript SDKs. Remove the old installation and install `talos-api` if migrating; changing a source does not replace an already installed skill automatically.

The [Word](./skills/docx), [PDF](./skills/pdf), [PowerPoint](./skills/pptx), and [Excel](./skills/xlsx) skills are independently written replacements using open tools. The old restricted scripts and templates are removed. These replacements cover common workflows and explicit verification limits, rather than claiming compatibility with every feature of the previous implementations.

The research and frontend skills originate from [Google Gemini DemoLab](https://github.com/google-gemini/demolab/tree/6a5e364114af46a31afd64f833a41e3d83271da6). Their Talos adaptations preserve Google Gemini authorship and the original license. Upstream performance claims are not Talos evaluation results.

See [Talos adaptation notes](./TALOS_ADAPTATION.md) for scope, CLI behavior, source revisions, and migration details. Talos discovers individual `skills/<name>/SKILL.md` directories and reads native display metadata from `agents/talos.yaml`. No repository-wide compatibility manifest or plugin collection registration is required.

## Licensing and attribution

Every current skill includes an Apache 2.0 license. Original notices and [third-party notices](./THIRD_PARTY_NOTICES.md) remain applicable. Bundled libraries, fonts, and assets retain their own terms; this is not a blanket license for every third-party component.

Talos adaptations identify the changed upstream files. Independently written skills identify Talos contributors as their author. Upstream copyright notices and origins are preserved; inclusion does not imply upstream endorsement or grant trademark rights. The replaced restricted document materials remain in Git history, so their historic terms still matter if checking out or distributing older revisions.

Imported skills include a `NOTICE.md` with upstream authorship and immutable source links. These notices and license files ship with skill archives but are separate from runtime instructions. Talos discovery injects catalog summaries; explicit selection loads `SKILL.md`. It does not automatically inject repository history, attribution notices, or license texts. Explicitly reading those files remains possible when requested.

## Contribute and validate

Start from [template/SKILL.md](./template/SKILL.md), [template/agents/talos.yaml](./template/agents/talos.yaml), and the [specification reference](./spec). Use English in code and documentation. Include a precise name and description, keep a skill self-contained, and reference only tools and destinations that actually exist. Never mechanically rename a third-party API or license holder.

Record upstream revisions and mark modifications for adapted skills. Use independently authored implementations when an upstream license does not grant the required rights. Use a unique skill directory and frontmatter name. Put `display_name` and `short_description` at the top level of `agents/talos.yaml`, using the exact keys supported by the Talos loader. Preserve upstream author and source fields in the skill; UI labels do not replace attribution.

The metadata validator requires PyYAML:

```sh
uv run --with pyyaml python skills/skill-creator/scripts/quick_validate.py skills/<name>
uv run --with pyyaml python -m unittest discover -s tests -v
uv run --with pyyaml python -m unittest discover -s skills/skill-creator/tests -v
python3 -m unittest discover -s skills/mcp-builder/scripts -p test_evaluation.py -v
```

The CLI evaluators use `talos exec`, configured `provider:model` selections, and canonical transcript exports. The skill evaluator isolates each query's local state; the MCP evaluator uses existing Talos MCP installations. Neither bypasses permissions. See the respective skill instructions before running model-backed evaluations.
