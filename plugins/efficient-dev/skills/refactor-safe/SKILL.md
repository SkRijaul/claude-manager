---
name: refactor-safe
description: Safe incremental refactoring steps. Use when the user asks to clean up, restructure, split large files or rename.
---
# Safe refactor
1. Grep all usages first (`Grep` symbol across `lib/`).
2. Change in small steps; analyze after each step.
3. Keep public behaviour, DB schema, and saved-data formats (SharedPreferences keys, backup JSON) unchanged unless asked.
4. Split big widgets into private `StatelessWidget`s in the same file before moving to new files.
5. Finish with `flutter analyze` and a summary of moved/renamed symbols.
