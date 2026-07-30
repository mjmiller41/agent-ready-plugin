# Harness Portability

Agent Ready started as a Claude Code plugin (forked from
[Claude SEO](https://github.com/AgriciDaniel/claude-seo)) and is being kept
usable from other coding-agent harnesses. The repo has three layers with
different portability:

| Layer | Path | Portable? |
|---|---|---|
| Scripts | `scripts/*.py`, `bin/agent-ready` | Fully portable — plain Python + shell launcher |
| Skills | `skills/*/SKILL.md` | Fully portable — plain [Agent Skills](https://agentskills.io/specification) frontmatter (`name` + `description` + Markdown body) |
| Subagents | `agents/*.md` | Body portable; frontmatter (`model`, `maxTurns`, `tools`) is Claude-Code-specific |
| Plugin manifest / hooks | `.claude-plugin/`, `hooks/` | Claude Code only |

## Layer 1: Scripts

`bin/agent-ready run <script.py> [args...]` is a plain bash launcher that
finds a Python 3.10+ interpreter and runs the bundled tool. It has no
Claude-Code dependency. From any harness that can execute shell commands:

```bash
./bin/agent-ready run render_page.py https://example.com --mode auto --json
```

## Layer 2: Skills

`skills/*/SKILL.md` files already conform to the plain
[Agent Skills specification](https://agentskills.io/specification): YAML
frontmatter with `name` + `description`, then a Markdown instruction body.
That's the same convention read natively by Claude Code, by
[pi](https://github.com/badlogic/pi-coding-agent) (which implements the
Agent Skills standard directly, per its `docs/skills.md`), and by other
compliant harnesses.

**To use in pi:** point pi's skill discovery at this repo's `skills/`
directory. Either add it to `settings.json`:

```json
{
  "skills": ["/path/to/agent-ready-plugin/skills"]
}
```

or symlink individual skills into a discovery path pi already scans:

```bash
ln -s /path/to/agent-ready-plugin/skills/seo-geo ~/.pi/agent/skills/seo-geo
```

No file changes needed — pi is explicitly lenient about the one place it
diverges from the strict standard (skill directory name doesn't have to
match the `name` field), and Agent Ready's skills already satisfy the
stricter rule anyway.

**Caveat:** the Claude-Code-specific frontmatter fields `user-invocable` and
`argument-hint`, and the `$1 $2` positional-argument convention in SKILL.md
bodies, are Claude Code slash-command conventions. Pi has its own prompt
template mechanism (`docs/prompt-templates.md`); those fields are ignored
harmlessly by pi's loader (unknown frontmatter fields are ignored), but a
skill invoked as `/skill:seo-geo <url>` in pi appends the argument as
`User: <args>` rather than substituting `$1`/`$2` — instructions that rely
on positional substitution should restate the expected argument shape in
prose so it still works when args arrive as a trailing user message.

## Layer 3: Subagents

`agents/*.md` are Claude Code Task-tool subagent definitions
(`name`, `description`, `model`, `maxTurns`, `tools` frontmatter + an
instruction body). Pi's custom-agent convention
(`.pi/agents/<name>.md` or `~/.pi/agent/agents/<name>.md`) only needs a name
and body; the Claude-only fields don't carry over.

Run the adapter to generate pi-compatible copies:

```bash
python3 adapters/pi/sync_pi_agents.py                 # writes to ~/.pi/agent/agents/agent-ready/
python3 adapters/pi/sync_pi_agents.py --out .pi/agents # project-local instead
python3 adapters/pi/sync_pi_agents.py --dry-run        # preview without writing
```

It strips `model`/`maxTurns`/`tools`, keeps `name`/`description`, and copies
the instruction body verbatim with a comment noting which fields were
dropped and how to regenerate. Re-run after pulling upstream `agents/*.md`
changes — it's idempotent.

Once generated, invoke one the same way as any other custom subagent, e.g.
via pi's `subagent` tool with `subagent_type` set to the agent's name.

## Layer 4: Plugin manifest and hooks

`.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, and
`hooks/hooks.json` are Claude Code plugin-system files
(`${CLAUDE_PLUGIN_ROOT}` substitution, `PostToolUse` hook matchers). Other
harnesses ignore this directory entirely; there is no equivalent to
generate for them since the plugin/marketplace concept is Claude-Code-only.
Layers 1–3 above are what makes the actual functionality reachable
elsewhere.
