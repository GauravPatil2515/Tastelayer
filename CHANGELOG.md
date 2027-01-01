# Changelog

## 0.1.0 (unreleased)

- Brief parsing, context inference, 72-family font index, typography ranking.
- OKLCH palettes with contrast validation; three design directions.
- Browser previews and audit; DESIGN.md, token and CSS export.
- CLI, MCP server, benchmark dry run, blind study page, research notes.
- `fonts specimen`: specimen pages and screenshots with glyph and fallback checks.
- Fixed: MCP generate, audit and consistency tools failed inside the server's event loop.
- Fixed: some valid brand colours and `#RGB` crashed generation; other formats are now
  rejected with a clear message.
- Fixed: an approval could be exported under another business's brief. Approvals made
  before this change need `select` again.
- Fixed: a very long headline word stopped generation.
- Fixed: the font index stored relative paths, so CLI and MCP failed from other
  directories. Rebuild older indexes with `tastelayer fonts index`.
