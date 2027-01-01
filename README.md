# TasteLayer

Design decisions for coding agents: a brief goes in; three audited design
directions and an exportable design system come out. Deterministic, local, no paid
APIs. Whether people prefer its output has not been measured yet.

## Setup

    python3.11 -m venv .venv && . .venv/bin/activate
    pip install -e ".[dev]"
    python -m playwright install chromium
    bash scripts/fetch_fonts.sh
    tastelayer fonts index

## Use

    tastelayer init -p demo
    tastelayer directions examples/briefs/paperly.json -p demo
    tastelayer select direction-02 -p demo
    tastelayer export -p demo
    tastelayer audit demo/.tastelayer/run/previews/direction-02.html -p demo
    tastelayer fonts specimen examples/briefs/paperly.json --out runs/specimens

Also: analyze, palette, fonts recommend, compare, feedback,
benchmark plan (dry run), benchmark report.

Feedback is stored but does not yet change ranking.

## MCP

Command tastelayer-mcp (stdio). For Claude Code:

    claude mcp add tastelayer -- /absolute/path/.venv/bin/tastelayer-mcp

Set TASTELAYER_FONT_INDEX if the index is elsewhere. retrieve_references reports
unavailable until a licensed reference set exists.

## Test

    python -m pytest -q

See docs/architecture.md and docs/research-status.md.

## License

MIT, see LICENSE. The third-party baseline prompt in benchmark/systems/external/
keeps its own Apache 2.0 license. Fonts are fetched separately under their own
licenses.
