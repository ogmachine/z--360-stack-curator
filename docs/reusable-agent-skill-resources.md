# Reusable agent skill and plugin resources

## Integrated source

[`YLynnLee/lynn-skills`](https://github.com/YLynnLee/lynn-skills) is now represented in the stack as an on-demand, use-case-specific agent-skill plugin. Its published skills cover:

- **reference-to-style** — turns screenshots, live sites, Figma frames, and moodboards into a measured style guide, design tokens, a visual board, and verification material.
- **flowmap** — diagrams code, systems, decisions, or processes with claims linked to source evidence and uncertain paths marked for confirmation.
- **interview-me** — gathers and clarifies source material through a one-question-at-a-time interview.

The collection's distinguishing combination is broad reference input, measurable design artifacts, evidence-traced diagrams, and a portable `SKILL.md` format. It is installable through the Claude Code/Codex/Copilot plugin marketplace or `npx skills`, with additional agent paths documented by the source.

The stack records this resource in `data/agent-skill-resources.json`, adds `design-style-extraction` and `design-token-extraction` to the capability taxonomy, and makes the style-extraction and flowmap skills available on demand in `data/architecture.yaml`.

## Top 10 reusable skill/plugin resources by stars

Repository star counts were read from GitHub on **2026-12-04**. This is a curated comparison of dedicated reusable skill collections, frameworks, plugins, and catalogs—not a claim to enumerate every GitHub repository. Broad AI apps that only mention skills are excluded. The initial Lynn Skills repo is the comparison baseline and is not included in the ranking.

| Rank | Repository | Stars | Resource shape | Distinction and overlap with Lynn Skills |
|---:|---|---:|---|---|
| 1 | [mattpocock/skills](https://github.com/mattpocock/skills) | 339,263 | Engineering skill collection | Broad engineering skills from an `.agents` directory. Same reusable skill model; no direct reference-to-style or evidence-linked diagram overlap. |
| 2 | [obra/superpowers](https://github.com/obra/superpowers) | 332,694 | Composable skills framework and methodology | Full software-development process with multi-agent installation routes. Strong packaging/workflow overlap, but software delivery rather than visual-reference analysis. |
| 3 | [affaan-m/ECC](https://github.com/affaan-m/ECC) | 316,405 | Agent harness, plugin, and skill suite | Large engineering harness combining skills with memory, security, and agent adapters. Overlaps in multi-agent distribution, but is a broader coding-agent operating system. |
| 4 | [anthropics/skills](https://github.com/anthropics/skills) | 204,312 | Official skill examples and collection | Demonstrates Claude skills across creative and technical tasks. Shares the skill-folder pattern and some design territory; Lynn Skills focuses on multi-agent reach and measured outputs. |
| 5 | [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) | 125,529 | Design-focused agent skills | Art direction, visual references, and browser checks make this the closest high-star content overlap with `reference-to-style`. Lynn Skills is more explicit about measured palette/type/spacing, tokens, a saved board, and verification. |
| 6 | [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | 122,598 | Production engineering skills | Organizes workflows around define, plan, build, verify, review, and ship. Shares reusable process guidance, but not the source's specific design or flowmap outputs. |
| 7 | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | 121,941 | Design skills and vocabulary | Helps coding agents polish, critique, and audit UI. Adjacent to style application and visual critique; less focused on extracting measured tokens from supplied references. |
| 8 | [tt-a1i/archify](https://github.com/tt-a1i/archify) | 103,304 | Multi-agent visual-diagram skill | Creates interactive diagrams, one-page answers, and story/PR walkthroughs. Overlaps with `flowmap`'s diagram use case; `flowmap` distinguishes itself by tracing diagram claims to evidence and marking guesses. |
| 9 | [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) | 82,272 | Single-purpose multi-phase skill with scripts and schemas | Security-specific rather than design-related. A useful implementation analogue for validation gates and auditable outputs, not a functional duplicate. |
| 10 | [ComposioHQ/awesome-claude-skills](https://github.com/ComposioHQ/awesome-claude-skills) | 80,993 | Curated skill/resource catalog | Indexes skills and tools rather than providing one integrated, portable skill suite. Overlaps on discovery only; it can surface alternatives without replacing Lynn Skills. |

Star counts measure repository popularity, not quality or task fit. The complete structured records, including distinctions, are in [`data/agent-skill-resources.json`](../data/agent-skill-resources.json).

## Closest reference-to-design-system matches

These smaller repositories are closer to the specific screenshot/Figma-to-style-system workflow than several of the high-star general skill collections above:

| Repository | Stars | Similarity and distinction |
|---|---:|---|
| [plugin87/ux-ui-agent-skills](https://github.com/plugin87/ux-ui-agent-skills) | 3,276 | Cross-agent design-system and accessibility suite with DTCG tokens and executable quality gates. Broader implementation toolkit; Lynn Skills is smaller and combines style extraction, source-linked diagrams, and interviews. |
| [bergside/design-md-figma](https://github.com/bergside/design-md-figma) | 161 | Figma plugin generates `DESIGN.md` and `SKILL.md` from existing local styles and variables. Close format match, but depends on a Figma file rather than arbitrary visual references. |
| [harrychuang/cursor-skills](https://github.com/harrychuang/cursor-skills) | 21 | Includes `design-system-extractor`, which gathers screenshot, Figma, project, and prototype evidence and audits tokens/components. More implementation- and audit-oriented. |
| [signerlabs/design-system-builder-skills](https://github.com/signerlabs/design-system-builder-skills) | 11 | Accepts a style description, screenshot, or Figma link and emits structured system artifacts, including machine-readable tokens. Closest output-level match to `reference-to-style`. |
| [WCF900905/screenshot-to-design-system](https://github.com/WCF900905/screenshot-to-design-system) | 8 | Extracts individual controls from screenshots into tokens and a component-library demo. Narrower reference coverage than Lynn Skills. |

## Discovery and installation layers

These resources complement skill authors by making skills easier to install or find; they are not substitutes for the source's authored workflows:

- [vercel-labs/skills](https://github.com/vercel-labs/skills) — open skills discovery and installation CLI (42,331 stars).
- [github/awesome-copilot](https://github.com/github/awesome-copilot) — community catalog of Copilot instructions, agents, skills, hooks, and plugins (41,830 stars).
- [VoltAgent/awesome-agent-skills](https://github.com/VoltAgent/awesome-agent-skills) — curated cross-agent skills index (37,780 stars).

## Redundancy assessment

- **Direct overlap:** `taste-skill` overlaps on reference-led visual direction; the smaller design-system extractors overlap on converting screenshots/Figma inputs into tokens or system documentation.
- **Partial overlap:** `impeccable` overlaps on design refinement, and `archify` overlaps with `flowmap` on diagrams. Their primary outputs and validation style differ.
- **Mostly complementary:** engineering, scientific, and security skill collections overlap in the reusable skill packaging pattern, not in the source's core workflows.
- **Catalogs and installers:** Vercel Skills, Awesome Copilot, VoltAgent, and Composio improve discovery or installation; they do not duplicate the source's skill content.
