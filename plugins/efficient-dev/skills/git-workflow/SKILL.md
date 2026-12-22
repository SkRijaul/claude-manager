---
name: git-workflow
description: Concise git workflow. Use when committing, branching, or preparing a release.
---
# Git workflow
- Commit only when the user asks. Branch off main first: `git switch -c feat/<short-name>`.
- Check `git status --short` and `git diff --stat` (not full diffs) before committing.
- Never commit secrets: `google-services.json`, keystores (`*.jks`, `key.properties`), `.env`. Before a repo goes public, also check for personal paths, emails and client names,
  and commit with the GitHub noreply address.
- Message: imperative subject ≤ 60 chars, blank line, why in 1–3 lines.
- Release: bump `version: x.y.z+build` in pubspec.yaml, tag `vX.Y.Z`.
