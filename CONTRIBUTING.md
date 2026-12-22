# Contributing

Found a skill that gives wrong or outdated advice? Open an issue with what you asked, what Claude did and what you expected.

For a pull request:

- Keep a skill short, and put long detail in a `references/` file beside `SKILL.md`.
- Give each skill a `name` that matches its folder and a `description` that says when to use it.
- Credit any project you adapted, with its licence, in `THIRD_PARTY.md`.
- Run `python scripts/check.py` before you push. CI runs the same check.

Files under `plugins/` are generated from my working copy. I apply an accepted change there and it comes back here in the next
update, so a pull request may be closed with a commit instead of merged. You will be credited in that commit.
