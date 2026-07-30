# Notice

**Agent Ready** is a fork of [Claude SEO](https://github.com/AgriciDaniel/claude-seo)
by [AgriciDaniel](https://github.com/AgriciDaniel) (Daniel Agrici), forked at
v2.2.4 (2026-07-30), MIT licensed. See `LICENSE` for the full text and
`CITATION.cff` for citation of the upstream project.

## Why this fork exists

Claude SEO is a strong, well-sourced automation of *content discovery*
best practices for AI search (technical SEO, schema, E-E-A-T content
quality, GEO/AI Overviews citability). It does not cover a distinct,
newer surface: whether a business is *reachable and actionable by
autonomous agents* — protocol-level discoverability (A2A/MCP), completing
a transaction end-to-end rather than just linking out to it, being
legible to a user's personal agent (e.g. Gemini Spark) via its
correspondence, and the zero-click economics of an AI answer that never
sends a click at all.

Agent Ready keeps the full upstream SEO/GEO engine intact and adds four
new capability areas on top (see `docs/AGENT-READINESS.md` once added):

1. **Protocol/endpoint readiness** — A2A Agent Card / MCP manifest / UCP
   discoverability linting.
2. **Transaction-completion audit** — can an agent actually finish a
   booking/order, not just find it.
3. **Correspondence readiness** — are business outputs (confirmations,
   invoices, receipts) structured for a personal agent to parse.
4. **Answer-sufficiency / zero-click economics** — does the business have
   any action embedded in an AI answer that never produces a click.

## What's inherited vs. new

- Inherited unchanged: `skills/seo*`, `agents/seo-*.md`, `scripts/`,
  `extensions/`, Google API integrations, schema/CWV/local/ecommerce
  tooling — full credit to the upstream project and its contributors
  (see `CONTRIBUTORS.md`, preserved as-is).
- New: anything under a `seo-agentready-*` or `agent-ready-*` prefix, plus
  cross-harness portability docs and adapters (below).

## Cross-harness portability

This project targets more than Claude Code. Two of its three layers are
already portable without changes:

- **Scripts (`scripts/*.py`, `bin/agent-ready`)** — plain Python invoked via
  a shell launcher. Any harness that can run `bash` can call
  `bin/agent-ready run <script.py> ...` directly.
- **Skills (`skills/*/SKILL.md`)** — written to the
  [Agent Skills specification](https://agentskills.io/specification)
  (`name` + `description` frontmatter + Markdown body). This is the same
  convention read natively by Claude Code, [pi](https://github.com/badlogic/pi-coding-agent)
  (which implements the Agent Skills standard directly), and other
  compliant harnesses. Point a harness's skill-discovery path (e.g. pi's
  `settings.json` `skills` array, or a symlink into `~/.pi/agent/skills/`)
  at this repo's `skills/` directory and every skill loads as-is.
- **Subagent definitions (`agents/*.md`)** — these use Claude Code's Task
  tool subagent frontmatter (`model`, `maxTurns`, `tools`), which is
  Claude-Code-specific. The Markdown body (the actual instructions) is
  harness-agnostic; only the frontmatter needs a per-harness adapter. See
  `docs/HARNESS-PORTABILITY.md` for the adapter pattern (e.g. copying to
  `.pi/agents/<name>.md`, keeping `name`/`description`, dropping the
  Claude-only fields).
- **`.claude-plugin/` and `hooks/`** — Claude Code plugin/marketplace
  manifest and PostToolUse hook wiring. Claude-Code-only; other harnesses
  ignore this directory entirely and use the skills/scripts layers above.
