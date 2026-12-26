---
name: firebase-flutter
description: Google sign-in with Firebase Auth and push notifications (FCM) in a Flutter app with a PHP backend - setup, token checks on the server, sending scheduled pushes to chosen groups of users, and local come-back reminders. Use when adding or fixing Firebase sign-in, push, or notification campaigns, in any project.
---

# Firebase in Flutter (with a PHP backend)

## Setup (Android)
- Package name in Firebase must equal `applicationId`. Put `google-services.json` in `android/app/`; never commit it to a public repo.
- Add every signing SHA-1 in Firebase: this laptop's debug key (`keytool -list -v -keystore %USERPROFILE%\.android\debug.keystore -alias androiddebugkey -storepass android`), the upload key, and Play's app-signing key after release. A missing SHA-1 = sign-in fails with error 10 (DEVELOPER_ERROR).
- Gradle: `id("com.google.gms.google-services")` in settings plugins (apply false) and in the app plugins. Without FlutterFire CLI, `Firebase.initializeApp()` with no options reads the json.
- `flutter pub add firebase_core firebase_auth google_sign_in firebase_messaging`.

## Google sign-in (google_sign_in 7.x)
- Call `await GoogleSignIn.instance.initialize()` once; sign in with `authenticate()` (not `signIn()`); `account.authentication.idToken` only.
- `FirebaseAuth.signInWithCredential(GoogleAuthProvider.credential(idToken: ...))`, then send `user.getIdToken()` to the server.
- Sign out of both `FirebaseAuth` and `GoogleSignIn.instance`. User closing the picker = `GoogleSignInException` with code `canceled`: show a calm "cancelled" message, not an error.

## Server checks the ID token (PHP, no secret)
RS256 against `https://www.googleapis.com/robot/v1/metadata/x509/securetoken@system.gserviceaccount.com` (cache by max-age),
`aud` = project id, `iss` = `https://securetoken.google.com/<project>`, `exp`/`iat`/`auth_time` with 5 min leeway, `sub` = uid,
`firebase.sign_in_provider` = `google.com`. Tests: sign fake tokens with a test key (Windows PHP needs `config => extras/ssl/openssl.cnf`).

## Push (FCM HTTP v1)
- Sending needs the service-account JSON on the server, outside the web folder. Get an OAuth token from a JWT
  (scope `https://www.googleapis.com/auth/firebase.messaging`), cache it ~55 min, POST to `/v1/projects/<id>/messages:send`, one message per device.
- App posts its FCM token (and language) after sign-in or start and on `onTokenRefresh`; delete tokens FCM answers `UNREGISTERED`/404.
- Scheduled pushes: a queue the shared host's cron works through (`php cli.php push` every 5 min), in batches with `curl_multi`, a log per
  (message, device) so a retry never sends twice. Groups of users = union of chosen categories; "All" overrides.
- Android 13+: ask for notification permission in context (see `play-policy`). Foreground messages need a local notification; background ones show by themselves.

## Come-back reminders (offline)
Local notifications scheduled on every app open (cancel and re-plan): a few days out, inexact (no exact-alarm permission), short, honest
text, a switch in settings. They work without internet; server pushes to "inactive" groups are the online half.

Ideas from firebase/agent-skills (Apache-2.0), rewritten.
