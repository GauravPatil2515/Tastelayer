# Architecture

Modular monolith, Python 3.11+, no required services or paid APIs.

    brief -> context.analyze -> directions.generate -> render -> audit (Chromium)
                                  ranking + color          |
    fonts.ingest -> data/fonts/index.json                  v
    CLI (cli.py) and MCP (mcp_server.py) -> service.py -> memory (.tastelayer/)
                                                    -> export (DESIGN.md, tokens, CSS)

| Module | Role |
|---|---|
| schema.py | shared Pydantic models |
| context.py | deterministic word-based inference with evidence |
| fonts.py | licence check, metrics and glyph coverage, HarfBuzz widths |
| ranking.py | hard eligibility rules, then transparent scores; pairing |
| color.py | OKLCH palettes, gamut mapping, WCAG contrast validation |
| directions.py | three structurally different directions, deduplication |
| render.py, audit.py | HTML previews; browser checks at six widths |
| export.py, memory.py | design files with diff and no silent overwrite; project state |
| preferences.py, study.py | Bradley-Terry baseline; blind A/B page |
| benchmark.py | dry-run prompts and manifests; vote report |
| analyze.py | reads existing fonts and colours from a project |

## Decisions

- Functions and modules, not the interface classes in the brief. Add an interface
  when a second implementation exists (first likely: FontRetriever, DesignRanker).
- JSON files for state; no SQLite or FAISS at 72 fonts.
- No ML dependencies yet; nothing learned has been shown to help.
- Industry is not an input to personality inference.
- Direction outputs are deterministic for a given brief and font index.
