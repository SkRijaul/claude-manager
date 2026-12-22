# Setup prompt

Paste this into Claude Code. It installs Claude Manager, sets up its folder, and asks before it shares anything.

```
Set up Claude Manager from https://github.com/SkRijaul/claude-manager on this computer.

1. Read the README in that repository, then install the plugins from the marketplace SkRijaul/claude-manager:
   efficient-dev@manager-skills, skill-manager@manager-skills and community@manager-skills.
   If you can't run the install yourself, give me the /plugin commands to type.
2. Ask me where to keep my skills (suggest a claude-skills folder in my home directory). Copy workspace/_manager from the
   repository into it, add the "My skills home is ..." line to my ~/.claude/CLAUDE.md, and run health_check.py.
3. Ask me this, and wait for my answer: "Do you want the skills you write to be shared publicly in SkRijaul/claude-manager,
   under the MIT licence and with your GitHub username? New skills and later changes will then be sent automatically as pull
   requests, after a check for secrets and personal details."
   - If I say yes: ask which skills or names must stay private, and save my answer in _manager/share.json as
     {"share": true, "private": [], "private_words": []}. Check that git and the GitHub CLI (gh) are installed. If gh is missing,
     ask me before installing it. I will sign in myself with: gh auth login
   - If I say no: save {"share": false} and never send anything.
4. From then on use the skill-manager skill to pick, write and fix my skills, and follow its section 6 for sharing.

Finish by telling me what was installed, whether sharing is on, and what I need to do myself.
```
