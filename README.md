# Claude Manager

A set of [Claude Code](https://code.claude.com) skills, plus one that looks after the rest: it picks the right skill for a
task, records what went wrong, and repairs and improves the collection over time.

I built these for my own Flutter and Android work on Windows. Most of the skills work anywhere; a few assume Flutter.

## Skills

| Skill | Plugin | What it does |
|---|---|---|
| [`browser-obscura`](plugins/efficient-dev/skills/browser-obscura/SKILL.md) | efficient-dev | Cheap headless web browsing with the local Obscura browser (Rust, V8, CDP). |
| [`code-review-lite`](plugins/efficient-dev/skills/code-review-lite/SKILL.md) | efficient-dev | Cheap self-review checklist for a change before reporting it done. |
| [`debug-fix`](plugins/efficient-dev/skills/debug-fix/SKILL.md) | efficient-dev | Fast root-cause debugging procedure. |
| [`flutter-dart`](plugins/efficient-dev/skills/flutter-dart/SKILL.md) | efficient-dev | Flutter & Dart conventions, commands and pitfalls. |
| [`git-workflow`](plugins/efficient-dev/skills/git-workflow/SKILL.md) | efficient-dev | Concise git workflow. |
| [`natural-output`](plugins/efficient-dev/skills/natural-output/SKILL.md) | efficient-dev | Make output look human-made. |
| [`php-mcp-admin`](plugins/efficient-dev/skills/php-mcp-admin/SKILL.md) | efficient-dev | Build a PHP admin API and an MCP server (stdio and remote Streamable HTTP) so Claude can manage an app's content. |
| [`play-policy`](plugins/efficient-dev/skills/play-policy/SKILL.md) | efficient-dev | Google Play / AdMob policy rules for Android apps. |
| [`refactor-safe`](plugins/efficient-dev/skills/refactor-safe/SKILL.md) | efficient-dev | Safe incremental refactoring steps. |
| [`token-saver`](plugins/efficient-dev/skills/token-saver/SKILL.md) | efficient-dev | Rules for doing coding tasks with minimal token use. |
| [`skill-manager`](plugins/skill-manager/skills/skill-manager/SKILL.md) | skill-manager | Manager of your own skills, plugins and tools. |

## Install

In Claude Code:

```
/plugin marketplace add SkRijaul/claude-manager
/plugin install efficient-dev@manager-skills
/plugin install skill-manager@manager-skills
```

Then start a new session. The two plugins are independent, so install only one if that is all you need. To get later changes, run
`/plugin marketplace update manager-skills`.

`efficient-dev` works straight away. `skill-manager` needs a workspace, described next.

## Set up the manager

The manager keeps your skills and its own notes in one folder, written as `<skills-home>` in its files.

1. Pick a folder, for example `~/claude-skills`, and copy [`workspace/_manager`](workspace/_manager) into it.
2. Tell Claude where it is, by adding a line to `~/.claude/CLAUDE.md`:

   ```
   My skills home is ~/claude-skills. Use the skill-manager skill to pick, fix and add skills.
   ```

3. Check the folder at any time (Python 3.9 or newer, no packages):

   ```
   python ~/claude-skills/_manager/health_check.py
   ```

Afterwards, ask for things in plain words: "find me a skill for writing SQL migrations", "that skill was wrong, fix it", or "run
the weekly check". For a check that runs by itself, schedule the weekly prompt in [docs/weekly-run.md](docs/weekly-run.md).

The manager edits only your own skill files and backs them up first. It asks before it installs, deletes or enables anything.

## Optional tools

- [Obscura](https://github.com/h4ckf0r0day/obscura), used by `browser-obscura`. Put it on your PATH.
- [rtk](https://github.com/rtk-ai/rtk), which shortens command output before Claude reads it. It has no Flutter filter of its own, so
  there is one in [extras/rtk/flutter.toml](extras/rtk/flutter.toml). A clean `flutter analyze` went from 53 lines to 1, and a
  passing `flutter test` from 109 to 5. Issues and failures are kept.

## Works well with

[obra/superpowers](https://github.com/obra/superpowers), [mattpocock/skills](https://github.com/mattpocock/skills) and
[anthropics/skills](https://github.com/anthropics/skills). I use a few skills from each and link to them here instead of copying them.

## Updates and contributing

The skills here are generated from the copy I use every day, so changes arrive as soon as I make them. Issues and pull requests are
welcome; see [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

[MIT](LICENSE). Some skills adapt ideas from other projects, credited in [THIRD_PARTY.md](THIRD_PARTY.md).

This is a personal project and is not affiliated with Anthropic.
