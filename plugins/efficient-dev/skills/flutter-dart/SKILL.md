---
name: flutter-dart
description: Flutter & Dart conventions, commands and pitfalls. Use when writing, fixing, building or testing Flutter/Dart code.
---
# Flutter / Dart quick guide

## Commands (Windows, run from project root)
Run these through the **Bash** tool: the rtk hook, if installed, compresses them (Flutter filters in
`extras/rtk/flutter.toml`): clean analyze → 1 line, passing tests → 1 summary line,
failures/errors always kept. Full raw output: `rtk recall <id>` (printed under the result). Raw run: `rtk bypass <cmd>`.
- Deps: `flutter pub get` · outdated: `flutter pub outdated`
- Lint: `flutter analyze` (fix errors first, then warnings)
- Format: `dart format lib test`
- Auto-fix lints: `dart fix --apply`
- Tests: `flutter test` (one file: `flutter test test/x_test.dart`)
- Release APK/AAB: `flutter build apk --release` / `flutter build appbundle --release`
  Never pass `--target-platform android-arm,android-arm64` to an AAB when plugins ship x86_64 .so files (jni, datastore):
  the bundle gets x86_64 plugin libs without libflutter/libapp and crashes on x86_64 devices. Build all ABIs.
- Builds and full test runs are heavy: start them through `laptop-health` (`heavy.py`), one at a time.
- Clean (only when build is weird): `flutter clean && flutter pub get`

## Code rules
- `const` constructors/widgets wherever possible; `final` fields.
- Check `if (!mounted) return;` (or `context.mounted`) after every `await` before using `context`/`setState`.
- Dispose controllers, streams, timers, ads in `dispose()`.
- Keep `build()` pure and cheap; no DB/IO calls inside it.
- Use `ListView.builder` for long lists; avoid nested `shrinkWrap` lists.
- Null-safety: prefer `?.`/`??` over `!`; parse DB maps defensively.
- Use `withValues(alpha: x)` not deprecated `withOpacity`.
- DB schema change ⇒ bump DB version + write `onUpgrade` migration; never drop user data.
- Platform-specific code: conditional imports (`if (dart.library.io)`), guard with `kIsWeb`.
- Strings shown to user belong in the project's strings file, not inline.

## Google policy
- Always follow Google Play + AdMob policy (user's standing rule). Before touching
  permissions, ads, notifications, reviews or release config, read the `play-policy` skill.

## Before finishing a change
1. `flutter analyze` has no new errors.
2. Bump `version:` in pubspec only when the user asks for a release.
