---
name: play-store-listing
description: Write and improve a Google Play listing - title, descriptions, keywords, screenshots, feature graphic, replies to reviews, store experiments - and recover from a Play rejection. Use when publishing an app, when installs or ratings are low, or when Google Play rejected an app or update.
---
# Google Play listing

Read `play-policy` first; it wins. Text follows `natural-output`. Android only.

## Before writing
Get the facts: what the app does, for whom, language and country, current listing, and the search terms and conversion from Play Console if the user
can share them. Look at the top five apps for the main search. Never invent user numbers, awards or reviews.

## Text
| Field | Limit | How |
|---|---|---|
| Title | 30 characters | App name plus the plain word people search for. No "best", "#1", "free", emoji or capitals for effect |
| Short description | 80 | One sentence: what it does for the reader. Don't repeat the title |
| Full description | 4,000 | Purpose in the first two lines, then features as things the user can do, then permissions, ads and contact |

- Search words appear where a sentence needs them. No keyword lists.
- Write each language fresh. Bengali users also search in English letters and mixed words, so use the words they type.
- Count characters with a script, not by eye.

## Pictures
- Icon 512x512, feature graphic 1024x500, at least 4 phone screenshots of 1080 px or more on the short side.
- The first two screenshots carry the main benefit. One short caption each, real app screens, readable at thumbnail size.
- Show only what the current version does. Replace names and numbers of real people with samples.

## Ratings and reviews
- Ask through the In-App Review API after a finished task, never at start. No reward, no "do you like it?" question first.
- Reply to low ratings: name the problem, say what was done or what to try, one line. No copied reply. Never offer anything for a changed rating.
- Fix the complaint that returns most often before changing the listing.

## Experiments
Play Console, Store listing experiments: one change at a time, at least a week, and until the console calls a result. With few visitors a week, improve by judgment instead.

## Rejected or removed
1. Get the full message: policy name, version code, the example given.
2. Match it to the exact policy page, then find it in the app, the manifest, the listing or the Data safety form. SDKs count too.
3. Fix the cause, look for the same problem elsewhere, raise `versionCode`, and check every active track, since an old build can keep the problem alive.
4. Appeal only when the decision is wrong: short, polite, with proof. The user sends it.
5. Never open a new account or re-upload under another name to get around a decision.

Limits and rules change: check them in Play Console Help before a release.
Ideas adapted from `appeeky/aso-skills` (MIT).
