# Skill catalog

Starter catalog. The manager keeps it current. Last reviewed: never.

| Skill | Plugin | What it does |
|---|---|---|
| `browser-obscura` | efficient-dev | Cheap headless web browsing with the local Obscura browser (Rust, V8, CDP). |
| `code-review-lite` | efficient-dev | Cheap self-review checklist for a change before reporting it done. |
| `debug-fix` | efficient-dev | Fast root-cause debugging procedure. |
| `flutter-dart` | efficient-dev | Flutter & Dart conventions, commands and pitfalls. |
| `git-workflow` | efficient-dev | Concise git workflow. |
| `natural-output` | efficient-dev | Make output look human-made. |
| `php-mcp-admin` | efficient-dev | Build a PHP admin API and an MCP server (stdio and remote Streamable HTTP) so Claude can manage an app's content. |
| `play-policy` | efficient-dev | Google Play / AdMob policy rules for Android apps. |
| `refactor-safe` | efficient-dev | Safe incremental refactoring steps. |
| `token-saver` | efficient-dev | Rules for doing coding tasks with minimal token use. |
| `skill-manager` | skill-manager | Manager of your own skills, plugins and tools. |

## Routing
- Any coding task: `token-saver`. After editing code: `code-review-lite`.
- Flutter or Dart: `flutter-dart`. Bug or failing build: `debug-fix`. Cleanup or rename: `refactor-safe`.
- Android permissions, ads, notifications or a release: `play-policy`.
- Anything people will read or see: `natural-output`.
