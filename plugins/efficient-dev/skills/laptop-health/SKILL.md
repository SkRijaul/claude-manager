---
name: laptop-health
description: Watch the laptop's heat, processor load, memory and battery in the background, and pace long jobs so it can rest. Use before any job likely to run over 5 minutes (batch PDFs, renders, builds, crawls, overnight work), or when the user asks about laptop health, temperature, heating or fan noise.
---

# Laptop health

`GUARD` = `python "<this skill>/kit/laptop_guard.py"`. Windows, no installs, no admin rights.

1. Start of a long job: run `GUARD watch 12` in the background. It samples once a minute; a second copy exits by itself.
2. Split the job into batches of 2 to 5 minutes. Between batches run `GUARD wait`, or in Python `import laptop_guard as g; g.start()`,
   then `g.rest()` after each batch. It waits while the laptop is hot or busy (10 minutes at most) and takes 45 seconds off per 10 minutes of work.
3. Use at most 4 workers at once, 2 after a REST message.
4. Before an overnight job, run one batch and compare free disk space before and after: a leak repeats hundreds of times.
   The watch warns below 5 GB free on C: or D:, and `g.rest()` ends the job below 2 GB.
5. `GUARD status` gives the current reading. History: `<skills-home>\_manager\laptop-health\<year-month>.csv`.

REST means: graphics chip or system sensor 80 C, processor 85% busy for 5 minutes, memory 93%, battery 25% and not charging, or
Windows slowing the processor because of heat. Limits are at the top of the script.

**Tell the user plainly what is measured.** Windows hides the processor's core temperature from normal programs. The system sensor can sit
near room temperature on some laptops (Acer A515-57G does), so load, slowdown and the graphics chip matter more than that one number.
