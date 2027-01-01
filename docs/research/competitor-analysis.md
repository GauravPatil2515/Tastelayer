# Competitor analysis

Inspected 2027-01-02. Scope of inspection: shallow clones; README files, the skill
or spec text, and selected source and data files. No system was run on our briefs,
so nothing here is a comparative quality result.

| System | Revision | Version | Licence |
|---|---|---|---|
| Anthropic frontend-design (anthropics/skills) | 719bc4d770751e89b8937629f83a2f87bcdef070 (2026-12-22) | n/a | Apache-2.0 (skill LICENSE.txt) |
| UI UX Pro Max (nextlevelbuilder/ui-ux-pro-max-skill) | 5e1febc244421e894ae354f2e8876978fda73977 (2027-01-02) | 2.15.0 | MIT (skill.json) |
| Impeccable (pbakaus/impeccable) | b6ac55db8e4d880695f2a5f03dc39e9facf0e839 (2027-01-01) | 4.13.24, engine 0.1.59 | Apache-2.0 |
| DESIGN.md (google-labs-code/design.md) | 326ec860e51fce0241ce4d750df0fe880a374759 (2026-12-09) | CLI 0.5.0, spec "alpha" | Apache-2.0 |

## Anthropic frontend-design

- Architecture: a single prompt file (SKILL.md); no code or data.
- Input and output: the user's brief and conversation; the agent writes the UI.
- Design decisions: two passes (token plan, self-review against the brief), then build and critique. Lists current AI-default looks to avoid on free axes, while saying the brief wins.
- Retrieval: none.
- Visual information: asks the agent to screenshot its own work if it can.
- Personalization: whatever is in the agent's memory or context; no preference model.
- Evaluation: none shipped in the skill directory.
- Integration: agent skill.
- Documented strengths: subject-grounded choices, quality floor (responsive, focus, reduced motion), writing guidance.
- Observed limitations: no deterministic checks or persistent record in the skill itself.
- Hypotheses: output quality depends on the host model; diversity across unrelated projects is limited without shared memory.

## UI UX Pro Max

- Architecture: CSV knowledge base plus Python scripts (search, design-system generator, preview, data validation).
- Data rows (line counts minus header are approximate): ui-reasoning ~194, colours ~194, products ~194, UX guidelines ~141, styles ~89, typography pairings ~74, Google Fonts ~1934.
- Input and output: text query and project name in; design-system recommendation out, optionally persisted as master plus page overrides.
- Design decisions: search results aggregated, then product-type decision rules from ui-reasoning.csv.
- Retrieval: lexical BM25 with evidence-coverage calibration.
- Visual information: none seen in the inspected retrieval code; other parts not audited.
- Personalization: persisted per-project system; no learned preference model seen.
- Evaluation: repository tests and data validation; no human preference study found in the inspected files.
- Integration: skill plus npm installer (ui-ux-pro-max-cli).
- Documented strengths: broad searchable catalogue, many stacks, design-system persistence.
- Observed limitations: recommendations are keyed to product type, which is the industry-stereotype risk TasteLayer wants to avoid.
- Hypotheses: similar briefs in one category converge on similar systems.

## Impeccable

- Architecture: agent skill with 24 commands, a CLI and edit hook, browser extension, live mode, and a Rust workspace (Cargo.toml present).
- Input and output: existing code, URL or brief; writes PRODUCT.md and DESIGN.md, edits UI, emits findings (text, JSON, SARIF).
- Design decisions: command-specific playbooks plus critique and audit.
- Retrieval: command-selected reference files.
- Visual information: rendered-page scan uses an installed Chrome or Edge; live mode renders variants.
- Personalization: per-project context files; inline ignores.
- Evaluation: 63 deterministic rules (README claim, not counted by us). No human preference study found in the README.
- Integration: many agents, CI, terminal. `npx impeccable detect` runs without an LLM.
- Documented strengths: deterministic detector, refinement commands, CI formats.
- Observed limitations: README says it is strongest on existing interfaces.
- Hypotheses: rules that penalise common patterns may push output toward a second recognisable style.

Impeccable overlaps heavily with our audit. Our audit is not a differentiator;
context-conditioned recommendation plus measured human preference would have to be.

## DESIGN.md

A format and tooling, not a recommender.

- Architecture: markdown with YAML tokens; CLI with an eleven-rule linter and exporters.
- Input and output: DESIGN.md in; lint findings or exported tokens out.
- Design decisions, retrieval, visual information, personalization: none.
- Evaluation: structural lint (broken references, component contrast, section order and others).
- Integration: we export it; `npx @google/design.md lint` passed our export with 0 errors.
- Strength: portable shared contract between agents.
- Limitation: "alpha" spec, so pin the CLI version.

## Google Fonts

Data source rather than competitor. Corpus revision used:
d50d12f162efc7bde4ce60f64b03949c56c9f317 (2026-12-25). Per-family METADATA.pb and
licence files; see dataset-register.md.

## Integration opportunities

- DESIGN.md as the export contract (done).
- W3C design-token style JSON (exported; conformance not validated).
- Run `impeccable detect` as an independent second auditor in the benchmark.
- MCP for agent-neutral access (done).
