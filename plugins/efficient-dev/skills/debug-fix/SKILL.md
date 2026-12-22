---
name: debug-fix
description: Fast root-cause debugging procedure. Use when the user reports a bug, crash, error message, failing build or wrong behaviour.
---
# Debug procedure (minimal tokens)

1. Get the exact error text / stack trace. Take the top frame inside the project (`lib/...`).
2. Grep for the symbol/message; read only ~40 lines around it.
3. Form one hypothesis, verify by reading the caller or data path. Don't speculate across many files.
4. Fix the root cause with the smallest edit. No unrelated refactors.
5. Verify: `flutter analyze` (and the relevant test or a run step if available).
6. Report: cause (1 line), fix (file:line), how verified.

Common Flutter causes: `setState`/context after `await` without mounted check; null from DB/JSON; missing `await`; Gradle/JDK mismatch (`hs_err_pid*.log` = JVM out of memory → raise `org.gradle.jvmargs` in `android/gradle.properties` or close apps); plugin version conflicts (`flutter pub deps`).
