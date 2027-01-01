# Status (2027-01-02)

## Starting state
The repository held only TASTELAYER.md (planning notes; its claims are unverified).

## First milestone checklist
- [x] Brief from JSON or text, validated context
- [x] 50 licensed font families, extracted metadata and metrics
- [x] Rendered specimen pages (`fonts specimen`) and fonts in previews
- [x] Ranked typography, accessible palettes, three directions
- [x] Browser previews, DESIGN.md/CSS/JSON export, deterministic checks, CLI
- [x] CLI and MCP, 20 development briefs, dry-run benchmark, blind study page
- [x] Research documents (partial literature coverage)

## Observed weakness (manual look at all 5 demo briefs, 1440px and 375px)
- No broken layouts seen.
- Layout does not depend on the brief: direction 1 is always a light card row,
  2 a light ruled list, 3 a dark staggered stack. Across unrelated projects only
  type and colour vary, which is the homogenization this project aims to reduce.
- Direction 3 numbers its sections 01-03 even when the content is not a sequence.

## Not done
- No human votes, so the research question is unanswered.
- No learned ranker, embeddings, retrieval, visual references or personalization.
- 100 held-out briefs not written; B3-B5 prompt files absent; T1-T5 not runnable in the benchmark.
- Not implemented: logo or image colour extraction, annotation app in Next.js,
  active learning, style reference distribution, refinement loop, Tailwind/React
  adapters, PostgreSQL adapter, layered-background contrast beyond flagging.
- Audit results are automated checks, not WCAG certification. It was developed
  against our own templates; behaviour on third-party sites is untested.
- The CI workflow has not run (nothing pushed). Font tests skip there.
