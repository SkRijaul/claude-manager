---
name: code-review-lite
description: Cheap self-review checklist for a change before reporting it done. Use after editing code.
---
# Self-review checklist
- Does it compile/analyze clean? Any unused imports/vars?
- Null/empty/edge cases (empty list, zero, month boundaries, leap years, time zones)?
- Async: awaited? mounted checks? errors caught and surfaced?
- Data: migrations safe? backups/restore still compatible?
- UI: works on small screens, light and dark mode, portrait and landscape, long text?
- Matches existing patterns/names in the project?
Report only real problems found; don't narrate passing checks.
