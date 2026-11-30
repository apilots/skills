# Talos Skills

The official skill catalog maintained by [Talos](https://github.com/apilots/talos). Skills are folders of task instructions, scripts, and supporting resources that an agent loads when relevant to a request. They follow the [Agent Skills standard](https://agentskills.io).

> Talos adaptation: this repository overview and its installation instructions have been rewritten for Talos from the upstream Anthropic skills repository. Individual skill contents, author metadata, and license files retain their upstream terms and attribution.

## Use with Talos

Open **Plugins** in Talos, select the intended Computer, and browse the **Skills** catalog. Inspect a skill's instructions and license before installing it. After installation, select it from the chat composer's `$` suggestions and describe the task.

From the CLI, first check the configured sources:

```sh
talos plugin marketplace list
```

If this repository is not already configured, add it:

```sh
talos plugin marketplace add https://github.com/apilots/skills --reference main
```

Install individual skills by their declared names:

```sh
talos plugin skill add deep-research
talos plugin skill add gemini-frontend-design
talos plugin skill list
```

When a name appears in multiple sources, use `name@marketplace` with the display name or source ID shown by `talos plugin marketplace list`. Installation and availability belong to the selected Worker. See the [Talos plugin CLI reference](https://github.com/apilots/talos/blob/main/docs/reference/PLUGIN_CLI.md) for source refreshes, updates, and remote Workers.

A skill supplies workflow guidance; it does not grant tool permissions. Some upstream instructions refer to tools or host features that may not be available in every Talos environment.

## Catalog

- [skills](./skills): Skills for design, development, research, communication, and document workflows. Each skill has its own licensing conditions; see below.
- [spec](./spec): Agent Skills specification reference.
- [template](./template): Minimal skill template.

### Gemini DemoLab skills

The following skills are imported unchanged from [Google Gemini DemoLab](https://github.com/google-gemini/demolab/tree/6a5e364114af46a31afd64f833a41e3d83271da6) at revision `6a5e364114af46a31afd64f833a41e3d83271da6`:

| Skill | Description | License |
| --- | --- | --- |
| [deep-research](./skills/deep-research) | Conduct multi-agent research with primary-source verification and cited reports; use for broad surveys and complex comparisons. | [Apache 2.0](./skills/deep-research/LICENSE.txt) |
| [gemini-frontend-design](./skills/gemini-frontend-design) | Design and build polished web interfaces with guidance on layout, typography, imagery, motion, and visual verification. | [Apache 2.0](./skills/gemini-frontend-design/LICENSE.txt) |

These skills retain their upstream names, metadata, and instructions. DemoLab's frontend guidance was developed for Gemini models; its upstream evaluation results do not establish Talos performance.

## Licensing and upstream attribution

This catalog includes work from [Anthropic's skills repository](https://github.com/anthropics/skills) and [Google Gemini DemoLab](https://github.com/google-gemini/demolab). Talos maintains this catalog independently; inclusion does not imply endorsement by either upstream author. Original authorship, copyright notices, license texts, and third-party notices remain applicable.

Licensing is per skill and bundled component. Many skills include Apache 2.0 licenses. Those licenses permit modification and redistribution subject to their conditions, including retaining the license and applicable notices and identifying modified files. They do not grant upstream trademark rights. No single Apache 2.0 license is asserted over the entire repository.

The existing [docx](./skills/docx/LICENSE.txt), [pdf](./skills/pdf/LICENSE.txt), [pptx](./skills/pptx/LICENSE.txt), and [xlsx](./skills/xlsx/LICENSE.txt) license files contain restrictive Anthropic terms, including prohibitions on copying, derivative works, and redistribution. Their presence in this repository does not establish permission to distribute or use them with Talos. Separate authorization or independently licensed replacements are needed for that purpose. Their contents and licenses are preserved without modification in this update.

Where a skill does not include an explicit license, confirm its licensing with the upstream rights holder before redistribution. Do not infer a grant from adjacent skills. See [Third-Party Notices](./THIRD_PARTY_NOTICES.md) for provenance and bundled-component notices.

## Claude Code compatibility

The repository also retains a Claude Code marketplace manifest. To register this Talos-maintained catalog and install its example collection:

```text
/plugin marketplace add apilots/skills
/plugin install example-skills@talos-skills
```

The marketplace identity is now `talos-skills`; users of the previous `anthropic-agent-skills` identity should re-register this repository. Existing plugin names are retained. The document-skill collection remains subject to the restrictions above.

## Add a skill

Use [template/SKILL.md](./template/SKILL.md) as a starting point. Put each skill in `skills/<name>/SKILL.md` with YAML frontmatter containing a unique lowercase, hyphen-separated `name` and a description of what it does and when to use it. Keep supporting scripts and resources in that skill's directory.

For imported skills, preserve the original license and attribution, record an immutable upstream revision, and mark any modified files. Register the skill in the appropriate collection in [.claude-plugin/marketplace.json](./.claude-plugin/marketplace.json) for Claude Code discovery; Talos discovers the individual skill directories.

Run the repository's validator for each new or changed skill:

```sh
python3 skills/skill-creator/scripts/quick_validate.py skills/<name>
```

The validator requires PyYAML. Check that every marketplace path exists and that each new skill is registered once. Keep source code, comments, and documentation in English.
