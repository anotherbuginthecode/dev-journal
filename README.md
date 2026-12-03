<p align="center">
  <img src=".github/cover.png" alt="dev-journal: Claude Code sessions turned into a daily dev journal" width="100%">
</p>

# dev-journal

[![test](https://github.com/anotherbuginthecode/dev-journal/actions/workflows/test.yml/badge.svg)](https://github.com/anotherbuginthecode/dev-journal/actions/workflows/test.yml)

An Agent Skill that reads your [Claude Code](https://claude.com/claude-code)
sessions for the day and writes one journal entry: what you were after, what
you got, what you learned, the dead ends, and ideas worth turning into posts
or articles.

## From sessions to journal

```mermaid
flowchart TD
    Command["/dev-journal today"] -->|Selects the current project's sessions for today| Collect
    Sessions["Claude Code transcripts (.jsonl)"] --> Collect["collect_sessions.py"]
    Collect -->|Filters and condenses| Digest["Session digest"]
    Digest -->|Claude writes| Entry["One daily journal entry"]
```

The collector keeps prompts, replies, and summaries of tool calls. It
shortens paths and drops raw tool output, injected system text, and subagent
transcripts. Claude uses the digest as evidence for every result, number,
and decision in the entry.

The entry goes to Notion, a Markdown or text file, or the chat. The config
file lives outside the skill and stores your destination, language, and
audience preferences.

**User documentation:** [`dev-journal/README.md`](dev-journal/README.md):
install, quick start, arguments, configuration, content profile, privacy,
limits.

**Example:** [`dev-journal/examples/demo`](dev-journal/examples/demo): two
invented sessions, the digest the collector keeps, and the entry written from
it.

## Install

As a Claude Code plugin, part of the
[anotherbuginthecode](https://github.com/anotherbuginthecode/skills) plugin,
which installs all of its skills:

```
/plugin marketplace add anotherbuginthecode/skills
/plugin install anotherbuginthecode@anotherbuginthecode
```

The command is then `/anotherbuginthecode:dev-journal`.

Or on its own, as a plain skill:

```bash
git clone https://github.com/anotherbuginthecode/dev-journal
ln -s "$PWD/dev-journal/dev-journal" ~/.claude/skills/dev-journal
```

The command is then `/dev-journal`. Run it with `setup` once, then with no arguments at the end of the day.

## Repository layout

```
dev-journal/                the skill: the only folder that ships
  SKILL.md                  entry point
  README.md                 user documentation
  scripts/
    collect_sessions.py     transcripts -> compact digest
    journal_config.py       config loader with defaults and checks
  references/config.md      config schema
  assets/                   example config and content profile template
  examples/demo/            invented transcripts, expected digest and entry
tests/                      unit tests for both scripts (stdlib only)
.github/                    cover image and CI
```

## Development

```bash
python3 -m unittest discover tests
```

See [`CLAUDE.md`](CLAUDE.md) for the rules every change follows.

## License

[MIT](LICENSE)
