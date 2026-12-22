---
name: token-saver
description: Rules for doing coding tasks with minimal token use. Use at the start of any coding, debugging or refactoring task in any project.
---
# Token-saving workflow

**Context**
1. Read the project notes (`CLAUDE.md`, `docs/PROGRESS.md`, memory) first; never re-explore what's documented. Update the notes at each milestone so a later resume reads one section, not the code.
2. Locate with Grep/Glob, then read only the matched range (`offset`/`limit`). Never re-read a file you just edited or already read unless it changed.
3. Skip generated/build dirs: `build/`, `.dart_tool/`, `android/.gradle`, `ios/Pods`, `*.g.dart`, `*.freezed.dart`, logs.

**Editing**
4. Small change → Edit with a minimal unique `old_string`. Many related changes across files → one script (python/sed) that asserts each match count, instead of many Edit calls.
5. Repetitive code (layouts, grids, design frames, test data) → write a small generator, don't hand-type it.
6. Batch independent tool calls in one message.

**Running things**
7. Cheapest check first: `analyze`/lint → unit tests → slow builds. Batch changes, then build once.
8. Long commands (builds, crawls) → run in background, filter to errors only (`… | grep -E "error|e: |FAILED|Built"`); never poll with sleeps, wait for the notification.
9. Big outputs (JSON, logs, dumps) → print counts and 1–2 samples, never the whole thing.
10. Prefer a CLI or API over GUI automation (an app's CLI/MCP beats clicking through it).

**Devices and images**
11. On a device, read UI as text first (e.g. `uiautomator dump`, filtered); screenshot only to judge visuals.
12. Downscale screenshots (~300 px wide), crop to the region in question, and combine several into one grid image before viewing.

**Agents and answers**
13. No subagents unless the user asks, except a web-fetch/research agent whose report you constrain to a compact format (counts, `date|name` lines, <200 words).
14. Short answers: what changed + `file:line`; no recaps or code dumps. Ask one question only when truly blocked.

## Session hygiene (user commands; suggest when it fits)
`/clear` between unrelated topics · `/compact` before a break or when long · `/context` at start to spot bloat · set model/effort once and keep it steady (heavy for planning, light for edits/tests).

## Lean standing context
`CLAUDE.md` = invariant rules only (a few hundred tokens). Install only skills/agents/hooks/MCP servers you use. Keep skills short.
