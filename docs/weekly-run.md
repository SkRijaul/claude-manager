# Weekly run

Use this prompt in a Claude Code scheduled task, or paste it in when you want a check. Replace `<skills-home>` with your folder.

```
Use the skill-manager skill. My skills home is <skills-home>.
Do section 3, the weekly self-heal and upgrade run, and follow every rule in section 4.
Start with: python "<skills-home>/_manager/health_check.py"
Keep the changes small and back up each file before editing it. Run the health check again at the end and restore the backup
if a change made it worse. Finish with a CHANGELOG entry and a short summary: healed, upgraded, waiting for my OK.
```
