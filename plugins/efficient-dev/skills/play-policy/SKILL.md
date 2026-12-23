---
name: play-policy
description: Google Play / AdMob policy rules for Android apps. Use before adding permissions, ads, notifications, reviews, data collection, or preparing a release, in any project.
---
# Google policy rules (always follow)

Standing rule from the user: every change must be permissible under Google Play
and AdMob policy. If a feature can't be done compliantly, use the compliant
alternative and tell the user what changed; never ship a policy risk silently.

## Permissions
- No `USE_EXACT_ALARM` / `SCHEDULE_EXACT_ALARM` unless the app's core function is an
  alarm clock or calendar. Reminders use `inexactAllowWhileIdle` (may be minutes late).
- No `QUERY_ALL_PACKAGES`, `MANAGE_EXTERNAL_STORAGE`, SMS/Call-log, background location,
  `REQUEST_INSTALL_PACKAGES`, accessibility service unless core + declared in Play Console.
- `POST_NOTIFICATIONS` (Android 13+): ask in context, re-ask sparingly with an explanation;
  if permanently denied, offer system settings — never nag or block the app.
- Request each runtime permission only when the feature needs it.

## Ads (AdMob)
- Interstitials only at natural breaks (after a task completes, between screens) —
  never on launch/exit, never mid-task, never stacked; frequency-cap them.
- No ads covering content or buttons, none placed so taps are accidental
  (keep distance from interactive controls), never inside notifications/dialogs.
- Native ads must show the "Ad" label + AdChoices; don't disguise as content.
- Use test ad unit IDs in debug; never click own live ads.
- Rewarded ads: clear opt-in, reward stated before viewing.

## Reviews / ratings
- Use the In-App Review API; don't ask "do you like the app?" before it (no gating),
  don't offer rewards for ratings, respect its quota (no custom repeated prompts).

## Data & privacy
- Data Safety form must match what the app + SDKs (Firebase, AdMob) collect.
- Privacy policy link required (in-app and Store) when collecting any personal data or using ads.
- Never log or transmit personal data without disclosure; AD_ID only with ads/analytics.
- Account creation ⇒ in-app account deletion path required.

## Release
- Target the latest required `targetSdk` (Play requirement each August).
- Ship AAB, keep `versionCode` increasing; no deceptive name/icon/metadata.
- Families/child audience ⇒ certified ad SDK settings only.

Store listing text, reviews and rejections: `play-store-listing`.

When unsure, check the current policy (play.google.com/about/developer-content-policy,
support.google.com/admob) before implementing.
