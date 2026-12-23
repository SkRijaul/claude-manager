---
name: laptop-health
description: Keep the laptop from hanging - watch heat, processor, memory, battery and disk space, run heavy jobs one at a time at low priority, and clear leftover temporary files. Use before any build, render, batch PDF, crawl or other job over about 2 minutes, before overnight work, and when the user says the laptop is slow, hanging, hot or full, or asks to clean up space.
---

# Laptop health

`KIT` = `<this skill>/kit`. Windows, no installs, no admin rights. Logs: `<skills-home>\_manager\laptop-health\`.

## Priority: what runs when
| Level | Jobs | Rule |
|---|---|---|
| 1 now | What the user is waiting for: answers, edits, small checks | Never held up |
| 2 one at a time | App builds, test suites, PDF batches, renders, installs | `python KIT/heavy.py -- <command>` |
| 3 when quiet | Cleanup, scouting, downloads, full rebuilds, overnight batches | Same, with `--mem 84`; after levels 1 and 2 |

`heavy.py` holds a shared turn, so jobs from different Claude sessions queue instead of piling up. It waits for memory below 90%, then runs
the command below normal priority. Exit code 75 means it did not start and says why: do level 1 work, then try again. Don't bypass it.
On a laptop with 8 GB, two heavy jobs together is the usual cause of a hang. Stop only programs you started.

## Long jobs
1. Run `python KIT/laptop_guard.py watch 12` in the background. It samples once a minute; a second copy exits by itself.
2. Split the job into batches of 2 to 5 minutes. Between batches run `laptop_guard.py wait`, or in Python `import laptop_guard as g; g.start()`,
   then `g.rest()` after each batch. It waits while the laptop is hot or busy (10 minutes at most) and takes 45 seconds off per 10 minutes of work.
3. Use at most 4 workers at once, 2 after a REST message.
4. Before an overnight job, run one batch and compare free disk space before and after: a leak repeats hundreds of times.
   The watch warns below 5 GB free on C: or D:, and `g.rest()` ends the job below 2 GB.
5. `laptop_guard.py status` gives the current reading.

REST means: graphics chip or system sensor 80 C, processor 85% busy for 5 minutes, memory 93%, battery 25% and not charging, or
Windows slowing the processor because of heat. Limits are at the top of the script.

## Disk space
1. `python KIT/disk_care.py` shows free space and leftovers and changes nothing. Add `--builds` for build output of apps
   untouched for 30 days, `--big` for emulators and the Gradle cache (slow).
2. Check first that no job is still using temporary files (PDF batch, build). If one is, wait for it to finish.
3. Show the user the list and sizes. After their yes: `python KIT/disk_care.py clean`. It deletes only the kinds named in the script, unchanged for
   12 hours and not open in any program. `disk_care.json` in the log folder adds temp folders, app folders and names to keep.
4. Emulators, SDKs, the Gradle cache, downloads, photos and personal folders: report the size, let the user decide each one.
5. Clean up after yourself: temporary files go in the session's scratch folder, and a script deletes its own work folder when it ends. When the same
   leftovers come back, fix the script that makes them.

Below 15 GB free on C:, tell the user before starting a build or a large download.

**Tell the user plainly what is measured.** Windows hides the processor's core temperature from normal programs. The system sensor can sit
near room temperature on some laptops (Acer A515-57G does), so load, slowdown and the graphics chip matter more than that one number.
