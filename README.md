<p align="center"><img src="docs/banner.svg" alt="Claude Manager: ask in plain words, and it picks the skill, does the work and learns from mistakes" width="100%"></p>

<p align="center">
  <a href="https://github.com/SkRijaul/claude-manager/actions/workflows/check.yml"><img src="https://github.com/SkRijaul/claude-manager/actions/workflows/check.yml/badge.svg" alt="Check status"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-14342E" alt="MIT licence"></a>
</p>

<p align="center">
  <a href="#install">Install</a> &nbsp;|&nbsp;
  <a href="#your-first-five-minutes">First five minutes</a> &nbsp;|&nbsp;
  <a href="#how-to-use-each-skill">Every skill</a> &nbsp;|&nbsp;
  <a href="#set-up-the-manager">Manager setup</a> &nbsp;|&nbsp;
  <a href="#if-something-goes-wrong">Help</a>
</p>

Skills are short guides that [Claude Code](https://code.claude.com) reads when a task calls for them. This is the set I use every day
for Flutter, Android and PHP work on Windows, plus a manager that keeps the set in order. Most of it works on any system.

| Skill | What it does |
|---|---|
| [`token-saver`](#token-saver) | Keeps a session cheap: search before reading, read only the lines needed, run the quickest check first. |
| [`debug-fix`](#debug-fix) | Goes from the error text to the cause, makes the smallest fix and checks it. |
| [`code-review-lite`](#code-review-lite) | A short self-check after a change: empty lists, missing awaits, migrations, small screens, dark mode. |
| [`refactor-safe`](#refactor-safe) | Splits, renames or tidies code in small steps without changing what it does or how data is saved. |
| [`git-workflow`](#git-workflow) | Commits, branches and releases, with a check for secrets first. |
| [`flutter-dart`](#flutter-dart) | Flutter and Dart commands, code rules and the mistakes that cost the most time. |
| [`play-policy`](#play-policy) | Checks permissions, ads, notifications, ratings and data collection against Google Play and AdMob rules. |
| [`php-mcp-admin`](#php-mcp-admin) | Builds an admin API in PHP and an MCP server on top, so Claude can manage your app's content. |
| [`natural-output`](#natural-output) | Makes text, screens, images and code comments look like a skilled person made them. Has its own guide for Bengali. |
| [`browser-obscura`](#browser-obscura) | Reads web pages as clean text, saves a docs site as Markdown, lists a site's pages and takes screenshots, for far fewer tokens than a full browser. |
| [`skill-manager`](#skill-manager) | Picks skills, finds or writes missing ones, fixes them when they are wrong and checks the whole collection. |
| [`laptop-health`](#laptop-health) | Keeps a small laptop usable: runs heavy jobs one at a time at low priority, watches heat and memory, and finds leftover temporary files. |
| [`play-store-listing`](#play-store-listing) | Writes and improves a Google Play listing, plans screenshots, answers reviews and works through a rejection. |
| [`firebase-flutter`](#firebase-flutter) | Google sign-in with Firebase Auth and push notifications (FCM) in a Flutter app with a PHP backend - setup, token checks on the server, sending scheduled pushes to chosen groups of users, and local come-back reminders. |

## Install

You need Claude Code. Type these inside it, one at a time:

```
/plugin marketplace add SkRijaul/claude-manager
/plugin install efficient-dev@manager-skills
/plugin install skill-manager@manager-skills
/plugin install community@manager-skills
```

Start a new session and the skills are ready.

`efficient-dev` holds the everyday skills and works straight away. `skill-manager` is optional and needs a
[small setup](#set-up-the-manager). `community` is optional too: it holds [skills shared by other users](#community-skills).

| To do this | Type |
|---|---|
| Get the latest version | `/plugin marketplace update manager-skills` |
| Remove a plugin | `/plugin uninstall efficient-dev@manager-skills` |

### Or let Claude set it up

Paste the [setup prompt](docs/setup-prompt.md) into Claude Code. It installs everything, sets up the manager and asks whether you want
to share your own skills.

## Your first five minutes

Open a project in Claude Code and ask for something the way you would ask a colleague:

```
flutter analyze shows 12 issues. Fix them and keep token use low.
```

Claude reads the descriptions and loads the skills that fit, here `flutter-dart` and `token-saver`. You don't have to name them.

To choose one yourself, type its full name:

```
/efficient-dev:debug-fix The app closes when I rotate the phone
```

## How to use each skill

### token-saver

Keeps a session cheap: search before reading, read only the lines needed, run the quickest check first.

You could say:

```
Fix the date filter in the reports screen, and keep token use low.
```

Useful at the start of any coding task. It also reminds you when `/clear` or `/compact` would help. [Read the skill](plugins/efficient-dev/skills/token-saver/SKILL.md)

### debug-fix

Goes from the error text to the cause, makes the smallest fix and checks it.

You could say:

```
The app crashes when I open Settings. Here is the stack trace: ...
flutter build apk fails, find out why.
```

Paste the exact error. It saves the most time. [Read the skill](plugins/efficient-dev/skills/debug-fix/SKILL.md)

### code-review-lite

A short self-check after a change: empty lists, missing awaits, migrations, small screens, dark mode.

You could say:

```
Check what you just changed before we move on.
```

It reports only real problems. [Read the skill](plugins/efficient-dev/skills/code-review-lite/SKILL.md)

### refactor-safe

Splits, renames or tidies code in small steps without changing what it does or how data is saved.

You could say:

```
home_screen.dart is 1,800 lines. Split it up without changing behaviour.
```

[Read the skill](plugins/efficient-dev/skills/refactor-safe/SKILL.md)

### git-workflow

Commits, branches and releases, with a check for secrets first.

You could say:

```
Commit this on a new branch.
Prepare release 1.4.0.
```

It commits only when you ask. [Read the skill](plugins/efficient-dev/skills/git-workflow/SKILL.md)

### flutter-dart

Flutter and Dart commands, code rules and the mistakes that cost the most time.

You could say:

```
Add a search box to the student list screen.
Build the app bundle for Play Store.
```

[Read the skill](plugins/efficient-dev/skills/flutter-dart/SKILL.md)

### play-policy

Checks permissions, ads, notifications, ratings and data collection against Google Play and AdMob rules.

You could say:

```
Can I show a full-screen ad when the app opens?
Check the app against Play policy before I upload it.
```

Policies change, so confirm anything important on Google's own pages. [Read the skill](plugins/efficient-dev/skills/play-policy/SKILL.md)

### php-mcp-admin

Builds an admin API in PHP and an MCP server on top, so Claude can manage your app's content.

You could say:

```
Add an admin API for articles, with keys I can revoke.
Make an MCP server so Claude can add quiz questions.
```

[Read the skill](plugins/efficient-dev/skills/php-mcp-admin/SKILL.md)

### natural-output

Makes text, screens, images and code comments look like a skilled person made them. Has its own guide for Bengali.

You could say:

```
Rewrite this caption so it sounds like me: ...
এই লেখাটা স্বাভাবিক বাংলায় লিখে দাও: ...
This screen looks AI-made. Fix it.
```

Give it a sample of your own writing for a closer match. It won't invent facts, reviews or experiences. [Read the skill](plugins/efficient-dev/skills/natural-output/SKILL.md)

### browser-obscura

Reads web pages as clean text, saves a docs site as Markdown, lists a site's pages and takes screenshots, for far fewer tokens than a full browser.

You could say:

```
Read the go_router docs and tell me how redirects work.
Save the Riverpod docs offline and find how caching works.
Take a screenshot of localhost:8080.
```

Crawling needs Python and `pip install trafilatura scrapy`. JavaScript pages and screenshots need [Obscura](https://github.com/h4ckf0r0day/obscura) on your PATH. [Read the skill](plugins/efficient-dev/skills/browser-obscura/SKILL.md)

### skill-manager

Picks skills, finds or writes missing ones, fixes them when they are wrong and checks the whole collection.

You could say:

```
Which skill should I use for this?
Find a good skill for writing SQL migrations and fit it to my project.
That skill gave me the wrong command. Fix it.
Run the weekly check.
Share the skill we just wrote.
```

Set up its folder first: [Set up the manager](#set-up-the-manager). [Read the skill](plugins/skill-manager/skills/skill-manager/SKILL.md)

### laptop-health

Keeps a small laptop usable: runs heavy jobs one at a time at low priority, watches heat and memory, and finds leftover temporary files.

You could say:

```
My laptop hangs during builds. Find out why.
Show me what is filling my disk.
Run this batch overnight without overheating the laptop.
```

Windows only. It deletes nothing until you say yes. [Read the skill](plugins/efficient-dev/skills/laptop-health/SKILL.md)

### play-store-listing

Writes and improves a Google Play listing, plans screenshots, answers reviews and works through a rejection.

You could say:

```
Write the Play Store listing for this app in Bengali and English.
Google Play rejected my update. Here is the message: ...
```

Android only. It never invents user numbers, awards or reviews. [Read the skill](plugins/efficient-dev/skills/play-store-listing/SKILL.md)

### firebase-flutter

Google sign-in with Firebase Auth and push notifications (FCM) in a Flutter app with a PHP backend - setup, token checks on the server, sending scheduled pushes to chosen groups of users, and local come-back reminders.

[Read the skill](plugins/efficient-dev/skills/firebase-flutter/SKILL.md)

## Community skills

None yet. Yours could be the first.

### Share yours

The manager can send the skills you write to this repository, so everyone can use them.

1. It asks you once. Nothing is sent unless you say yes, and you can keep any skill private.
2. After that, it sends each new or changed skill by itself, as a pull request from your GitHub account.
3. Before sending, it looks for passwords, keys, email addresses, phone numbers and personal paths, and holds the skill back if it
   finds any. It can't recognise everything, so tell it which names and projects are private.
4. I read each pull request before merging it, because a skill gives instructions to other people's Claude.

You need [git](https://git-scm.com) and the [GitHub CLI](https://cli.github.com), signed in with `gh auth login`. Shared skills are plain
`.md` files under the MIT licence, with your username as the author. To stop, set `"share": false` in `_manager/share.json`.

## Set up the manager

The manager keeps your skills and its notes in one folder. Its files call that folder `<skills-home>`.

1. Download this repository and copy [`workspace/_manager`](workspace/_manager) into a folder of your choice, such as `~/claude-skills`.
2. Add this to `~/.claude/CLAUDE.md`, with your own path:

   ```
   My skills home is ~/claude-skills. Use the skill-manager skill to pick, fix and add skills.
   ```

3. Check that it works. This needs Python 3.9 or newer and no extra packages:

   ```
   python ~/claude-skills/_manager/health_check.py
   ```

What each file in that folder is for:

| File | Purpose |
|---|---|
| `health_check.py` | Looks for broken paths, manifests and skills. It changes nothing |
| `find_skills.py "topic"` | Lists the top-rated GitHub skills for a topic |
| `share_skills.py` | Sends your own skills here, if you agreed to share them |
| `LESSONS.md` | Mistakes and corrections waiting to go into a skill |
| `PROPOSALS.md` | Changes that need your yes, such as installing something |
| `CHANGELOG.md` | What the manager changed, and why |

It edits only your own skill files, backs them up first, and asks before it installs, deletes or switches on anything. To run a check
every week, schedule the prompt in [docs/weekly-run.md](docs/weekly-run.md).

## Shorter Flutter output

[rtk](https://github.com/rtk-ai/rtk) trims command output before Claude reads it. It has no Flutter filter, so I wrote
[one](extras/rtk/flutter.toml). On my own app:

| Command | Before | After |
|---|---|---|
| `flutter analyze`, no issues | 53 lines | 1 line |
| `flutter test`, all passing | 109 lines | 5 lines |

Issues, failing tests and stack traces stay in. To use it, install rtk, copy the file to rtk's `filters.toml`
(`%APPDATA%\rtk\` on Windows, `~/.config/rtk/` on Linux), then run `rtk trust`.

## If something goes wrong

**A skill doesn't load.** Start a new session, then look for it under `/plugin`. You can always call it by its full name.

**The manager can't find its files.** Check the path in `~/.claude/CLAUDE.md` and that `_manager` sits directly inside that folder.

**`rtk` ignores the Flutter filter.** Run `rtk trust` again. It has to be repeated after every edit to the file.

**A skill gives bad advice.** [Open an issue](https://github.com/SkRijaul/claude-manager/issues) with what you asked and what happened.

## More good skills

[obra/superpowers](https://github.com/obra/superpowers), [mattpocock/skills](https://github.com/mattpocock/skills) and
[anthropics/skills](https://github.com/anthropics/skills). I use a few from each and link to them instead of copying them.

## Contributing and licence

This repository is generated from the skills on my own computer, so my changes show up here soon after I make them. Issues and pull
requests are welcome; [CONTRIBUTING.md](CONTRIBUTING.md) explains how they are handled.

[MIT licence](LICENSE). Ideas adapted from other projects are credited in [THIRD_PARTY.md](THIRD_PARTY.md). This is a personal project
and is not affiliated with Anthropic.
