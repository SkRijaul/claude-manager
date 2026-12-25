# Code
The surrounding file is the style guide: match its naming, structure, error handling and comment density.
- Comments give a reason the code cannot show. Delete ones that narrate the next line, and banner dividers.
- Names use the domain's words (`dailyWage`), not `processData`, `handleItem`, `result2`.
- **Meaningful names everywhere (user's standing rule).** Every variable, parameter, field, lambda parameter, function and
  class says what it holds, in full words: `day` not `d`, `createdAt`/`time` not `t`, `student` not `s`, `question` not `q`,
  `error` not `e`, `response` not `res`. Allowed short names: `i`/`j` as plain numeric loop counters, `x`/`y` for coordinates,
  `_` for an unused value. Applies to new code and to any code you touch; fix the old short names you pass.
- Handle errors that can happen. Add a helper, option or class when a second caller exists.
- Commit: what changed and why, imperative, one line if that covers it. No list of every file.
- README: what it is, how to run it, what surprises people. Skip badges, feature emojis and claims like "blazing fast".
- User-facing strings follow writing.md or bengali.md.
