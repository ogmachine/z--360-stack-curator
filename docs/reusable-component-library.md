# Reusable Component Library Guide

**Purpose:** help move useful code, prompts, agent skills, design decisions, and operating workflows between projects and agent surfaces without rebuilding them or blindly copying incompatible parts.

**Evidence scope:** this guide uses the ten repositories supplied for this work, their public GitHub metadata and readable project files, the current conversation, and the linked public sources below. It does not claim access to unprovided chat logs or private workspaces in other agent products. Re-check live source repositories and licensing before adoption; catalog metadata was checked on 2026-12-02.

## Start here

1. **For an existing project:** use its own README, `AGENTS.md`, product/design brief, and checks as the first source of truth. The most reusable first-party assets are in [skill-sequence-manager](https://github.com/ogmachine/skill-sequence-manager/tree/main/.agents/skills), [soundwave-showcase](https://github.com/ogmachine/soundwave-showcase), and [probable-doodle](https://github.com/ogmachine/probable-doodle).
2. **For portable agent behavior:** keep project facts in `AGENTS.md`; package repeatable procedures as small `SKILL.md` folders; add tool-specific settings only where needed. Confirm each agent actually loads the files.
3. **For an app starting point:** reuse a close, maintained scaffold only after checking stack fit. [Open SaaS](https://github.com/wasp-lang/open-saas) is a fuller, MIT-licensed SaaS foundation but requires the Wasp framework; it is not the default for every project.
4. **For visual direction:** start from project-owned `DESIGN.md` / design tokens, then use prompt-and-demo libraries as references. Do not copy a visual blindly or assume demo code is reusable.
5. **Before merging or publishing:** pass the gates in [Adoption workflow and quality gates](#adoption-workflow-and-quality-gates).

## The system: one portable core, many surfaces

Treat a reusable component as more than code. It may be a tested UI component, prompt, skill, harness rule, workflow, design token, data schema, research method, or complete starter. Keep the **meaning and project intent** portable; adapt syntax, permissions, and integrations to each platform.

| Layer | Keep here | Reuse rule |
| --- | --- | --- |
| Project source of truth | GitHub repository, issue, product brief, decision record, tests | Link decisions to the project and preserve a change history. |
| Portable agent context | `AGENTS.md`, concise product/design docs, `.agents/skills/<skill>/SKILL.md` | Store stable context once; keep skills task-sized and reusable. Check target-agent discovery before relying on them. |
| Surface adapters | e.g. `CLAUDE.md`, `.github/`, editor rules, Lovable project instructions, MCP configuration | Keep only platform-specific deltas here; do not let adapters contradict the source brief. |
| Reusable implementation | UI components, scripts, schemas, API examples, starter repos | Reuse only after dependency, license, data, and deployment checks. Prefer one small vertical slice over a wholesale replacement. |
| Personalization | brand tokens, audience, voice, examples, workflow, data and permissions | Personalize in a project-owned layer; avoid editing upstream source assets in place. |
| Evidence and operations | tests, screenshots, checklists, release notes, rollback and handoff | Record what was actually tested, by whom/what, and where the result can be seen. |

**Surface map.** GitHub is the durable code/config/history layer. Lovable-connected projects in this portfolio state that pushes to the connected repository sync to Lovable, so coordinate changes on the connected branch and avoid rewriting published history. Notion, Miro, Figma, and Wix are available as connected surfaces in this work context; use them when they are part of the project workflow, but keep canonical decisions and file links in the project source of truth. A design board or agent conversation is not automatically synchronized with repo state.

## First-party library: your projects

These are the highest-fit starting points because they are already grounded in your portfolio. “Reuse” means inspect and adapt; it does not mean every file is ready to copy without checking its history, dependencies, and any bundled third-party licenses.

| Source | Reusable intelligence observed | Best first use | Fit / caution |
| --- | --- | --- | --- |
| [360 Stack Curator](https://github.com/ogmachine/z--360-stack-curator) | Repo/capability/agent schemas, capability taxonomy, agent matrix, portfolio status and automation docs | Keep this guide, source register, and later scoring/catalog here as the portfolio control plane | Strongest home for cross-project indexing. Validate generated metadata against reality; do not treat static capability scores as benchmark results. |
| [Skill Sequence Manager](https://github.com/ogmachine/skill-sequence-manager/tree/main/.agents/skills) | 26 `SKILL.md` files, including a numbered design sequence and focused skills for React, audits, design, writing, security, and critique | Select a small skill bundle for the task; adapt its order and inputs to the target project | Best local source for agent procedure. Review each skill and its provenance/license before distributing it outside your own projects. Avoid loading every skill for every task. |
| [Soundwave Showcase](https://github.com/ogmachine/soundwave-showcase) | `PRODUCT.md` defines audience, job, voice, and non-goals; `DESIGN.md` captures tokens, type, motion, signature moments, and anti-references; `AGENTS.md` has a Lovable history warning | Use as an example of a complete product+design brief and a visual-quality/anti-generic checklist | Strong reference for creative sites and design-led builds; its producer brand and dark palette are not universal defaults. |
| [Probable Doodle / Closet Command Center](https://github.com/ogmachine/probable-doodle) | PRD, checklist, browser-agent brief, sample data, staged workflow, completeness/readiness, manual review, import/export | Reuse its pattern of readiness gates, next-action worklists, draft-first integrations, and portable exports | Strong pattern for personal operations apps. Platform fees/policies change; its own docs require checking current official sources. Keep external publishing behind human review. |
| [Kizuna Dance](https://github.com/ogmachine/kizuna-dance) | Both `AGENTS.md` and `CLAUDE.md`, an admin hub, brand assets, plans, and substantial decision/handoff history | Mine for project continuity, multi-agent handoffs, brand context, and recovery notes | Large archive: distinguish current source-of-truth from superseded snapshots before reuse. Do not propagate historical decisions as current requirements. |
| [Design System Starter Kit](https://github.com/ogmachine/design-system-starter-kit) | Existing React/TanStack Start/TypeScript/Tailwind project base with `AGENTS.md` | Treat as the first-party UI foundation candidate for compatible projects; extract and document reusable components | Inspect actual component state and maturity before treating it as a stable shared package. Keep brand tokens separate from primitives. |
| [Brandable Slides Studio](https://github.com/ogmachine/brandable-slides-studio) and [Remix of Lovable Slides](https://github.com/ogmachine/remix-of-lovable-slides) | Presentation-oriented Lovable/Vite app starts | Compare their existing implementation before starting another slide/deck prototype | Similar purpose may create duplication. Pick one active canonical product or deliberately keep their scopes distinct. |
| [ZD Portfolio](https://github.com/ogmachine/zd_portfolio) | Detailed personal brand, proof points, role narrative, colors, and service language | Reuse verified biography/positioning as content data for personal-site or portfolio work | Treat facts as sensitive-to-change content: verify currency and audience before republishing. Keep style distinct from Soundwave. |
| [Operating Studio](https://github.com/ogmachine/operating-studio) | Agent/project instructions and a shared-platform positioning in the portfolio status board | Candidate home for reusable operating procedures after clarifying its product boundary | Current repo tree is sparse; do not assume hidden or external work is represented in GitHub. |

## External reusable source catalog

The links below are discovery and reference sources, not blanket endorsements. Prefer a specific file/template from a source over cloning a whole collection. License statements describe repository metadata or explicit README terms observed; some projects may use different terms for individual assets.

| Source | What it offers | Best use | Reuse and fit notes |
| --- | --- | --- | --- |
| [GitHub Awesome Copilot](https://github.com/github/awesome-copilot) | Community agents, instructions, skills, plugins, hooks, workflows, and a learning hub | Browse installable examples and inspect how a skill/plugin is packaged | MIT repository; check the license and requirements of any bundled or linked asset. Copilot-focused packaging may need adaptation for other tools. |
| [Best of Agent Harnesses](https://github.com/RyanAlberts/best-of-Agent-Harnesses) | Harness comparisons plus `AGENTS.md` setup, a minimal Python harness, and step-by-step playbooks | Compare harnesses; borrow a multi-agent briefing structure or learn the smallest agent loop | CC-BY-SA-4.0. The minimal harness is educational code, not automatically a production-safe runtime. Complexity may exceed non-dev needs. |
| [Anthropic Skills](https://github.com/anthropics/skills) | Agent Skills authoring guidance and example skills, including document workflows | Learn the skill folder/metadata pattern and use suitable file-generation examples | README says many skills are Apache-2.0, but not every asset should be assumed so; verify the exact folder/license. Claude-oriented implementation may need adapter testing. |
| [Vercel Agent Skills](https://github.com/vercel-labs/agent-skills) | Skills for React, web design, performance, composition, and deployment | Apply focused web-app implementation or review procedures | Repo metadata did not establish a clear license during this review; treat as **reference-only** until exact reuse terms are verified. Most useful for React/Next/Vercel stacks. |
| [VoltAgent Awesome Agent Skills](https://github.com/VoltAgent/awesome-agent-skills) | Large index of official/community skills across coding agents | Discover a focused skill by task or technology | MIT for the index repository; linked skills keep their own licenses. Discovery index, not proof that every listed skill is current or safe. |
| [Gemini Managed Agents Templates](https://github.com/google-gemini/gemini-managed-agents-templates) | Gemini agent examples: data analysis, document processing, news curation, repo maintenance, customer support, SEO, and more | Borrow task decomposition, agent instructions, and Gemini API payload patterns | README states Apache-2.0 for software and CC-BY for other materials. Gemini/API-specific; inspect secrets, tools, and side effects before adapting. |
| [Awesome Vibe Coding Websites](https://github.com/liyupi/awesome-vibe-coding-websites) | Website prompts, `DESIGN.md` files, and live demos | Compare visual directions and use prompts as a starting brief for a personal/noncommercial experiment | Prompts/text are CC BY-NC 4.0 per README: **not for commercial/client work** without separate rights. The full demo source is not generally included. |
| [Open SaaS](https://github.com/wasp-lang/open-saas) | Full-stack SaaS starter with auth, payments, email, jobs, UI, AI guidance, and deployment documentation | Start a substantial SaaS when its bundled feature set matches the product | MIT, actively maintained when checked; requires Wasp. Payments and deployment add operational/security work—do not add them just because the template includes them. |
| [Taskade Awesome Vibe Coding](https://github.com/taskade/awesome-vibe-coding) | Beginner-oriented discovery across prompt-to-app tools, workflows, and no-code/visual options | Find a lower-code surface before committing to a code-first build | CC-BY-4.0 list; entries have their own terms. Vendor feature/pricing comparisons change; verify on the vendor site. |

## Project-specific adoption map

| Project / portfolio lane | Reuse first | Useful external supplement | First success evidence |
| --- | --- | --- | --- |
| `brandable-slides-studio`, `remix-of-lovable-slides` | Existing slide product code and project instructions; compare before merging | Awesome Copilot instructions, prompt/demo gallery for visual ideas | One editable slide template renders correctly at target viewport and can be personalized without changing shared primitives. |
| `design-system-starter-kit` | First-party Tailwind/React foundation and current component patterns | Vercel skills as reference only pending license; Awesome Copilot skills | Token/component inventory, accessible states, and a consuming screen using the same API. |
| `soundwave-showcase`, `zd_portfolio` | Product/design briefs and project-owned brand facts | Website prompt gallery for noncommercial inspiration; design skills | Human approval of positioning, responsive screenshots, and no unverified copy or generic visual substitutions. |
| `skill-sequence-manager` | Existing 26-skill directory; test a small sequence on a real issue | Agent Skills guidance and cross-agent indexes | Each skill has a clear trigger, bounded procedure, output, and a passing test/example on the target agent. |
| `probable-doodle` | PRD/checklist/browser brief, readiness rules, draft-first workflow, export model | Gemini data/document examples for API patterns | A sample item passes the readiness check; generated text is reviewed; no marketplace action occurs without explicit confirmation. |
| `kizuna-dance` | Current product/brand source-of-truth plus handoffs | Agent Skills for carefully bounded production tasks | Confirm current artifacts against the active Wix/site source before using archived notes. |
| `operating-studio`, portfolio OS | `z--360-stack-curator` schemas, governance docs, repo catalog | Harness comparison; GitHub workflow examples | One project can be resumed from its canonical brief, current status, next action, and validation evidence by a different agent surface. |

## Adoption workflow and quality gates

Use this sequence for any candidate component, prompt pack, template, agent, or automation. A failed gate means pause, narrow the reuse, or record the blocker—not silently skip it.

### Gate 0 — Provenance and rights

- Record source URL, exact path/revision, retrieval date, author, license, and required attribution.
- Check whether terms cover code, text/prompts, images, fonts, and dependencies separately.
- **Pass:** rights and obligations are clear for this intended use. Unknown terms mean reference-only; non-commercial terms exclude client/commercial deployment unless permission is secured.

### Gate 1 — Outcome and fit

- State the user outcome, target project, end user, and time/effort this should save.
- Confirm language, framework, platform, data shape, runtime, and agent surface compatibility.
- **Pass:** one concrete task and a measurable expected output are defined; no second source of truth is introduced.

### Gate 2 — Safety and dependencies

- Inspect required permissions, secrets, external services, APIs, telemetry, data handling, install/deploy scripts, and write/publish side effects.
- Identify whether the asset is code to run, content to quote, a prompt to adapt, or inspiration only.
- **Pass:** dependencies are understood; secrets stay out of source; external writes, purchases, deletion, publishing, and public messaging require an explicit human checkpoint.

### Gate 3 — Personalization and scope

- Adapt the audience, brand, tone, accessibility needs, business rules, product non-goals, and examples using project-owned context.
- Keep shared implementation separate from local tokens/copy. Preserve upstream attribution and note local changes.
- **Pass:** project owner can explain what stays generic, what changed, and why; no incompatible template assumptions remain.

### Gate 4 — Small implementation

- Integrate one representative workflow/component behind a branch or safe preview; avoid replacing a working app wholesale.
- Keep a clear rollback path and capture baseline behavior before changes.
- **Pass:** the component works end-to-end in the real target project and remains editable by the owner/agent.

### Gate 5 — Verification

- Run the smallest relevant existing checks: build/typecheck, unit tests, schema validation, browser flow, and responsive/accessibility checks as applicable.
- Compare against acceptance criteria with observable evidence (test output, screenshot, sample input/output, or live preview).
- **Pass:** expected behavior works; no new critical errors, broken navigation, secret exposure, data loss, or unapproved external side effect.

### Gate 6 — Promote and make reusable

- Record source/license, local adaptations, tested agent surfaces, known limitations, owner, and refresh date.
- Promote to a shared template/skill only after a second use case confirms it is not overfit to one project.
- **Pass:** another project can discover, personalize, and validate it from its documentation without relying on hidden chat history.

**Quick score for prioritization:** rate 0–2 each for outcome fit, stack/surface fit, documentation quality, maintenance signal, portability, effort saved, and rights clarity (maximum 14). A high total does not override Gate 0 or Gate 2. Prefer high-fit assets with clear rights; defer low-fit/high-integration-cost sources.

## Personalization contract for a non-developer

When asking an agent to adopt a component, provide this short brief (plain language is fine):

```text
Project and repository:
What I want the user to be able to do:
Who it is for and what good looks like:
What must stay / what must change:
Examples I like and do not like:
Data or services involved (and what must remain private):
Actions the agent may take without asking:
Actions that require my approval:
How we will verify it works:
Preferred starting source (if known):
```

Ask the agent to first report **source, proposed reuse, assumptions, risks, files to change, and verification plan**; then make a minimal change; then show evidence and a handoff. This reduces context loss when moving between agents and visual builders.

## Recommended rollout

1. **Now — inventory and resume:** use the project-specific map above to pick one active repo; gather its current branch, README, `AGENTS.md`, product/design brief, issues, and tests. Do not treat GitHub inactivity alone as proof that the project is stale if work continued elsewhere.
2. **Next — package proven local assets:** nominate the most reusable skills from `skill-sequence-manager`; add provenance, triggers, inputs/outputs, and examples; test them in one web app and one non-code workflow before calling them cross-surface.
3. **Then — reduce duplication:** compare the two slide projects and the design-system starter; choose shared primitives and maintain one canonical implementation where useful, keeping brand/product variants separate.
4. **Ongoing — curate, do not hoard:** review the source register quarterly or when a source is adopted; update maintenance/license notes and remove links that no longer serve an outcome.

## Source note

The public repository links above are the source of truth for current contents and terms. This guide is a curated starting point, not legal advice, a security certification, or a claim that external assets have been tested in every project or agent surface.
