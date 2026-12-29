# Where things stand

Every session loads this page first. Keep it true and under 60 lines. What was done, and why, goes in `docs/LOG.md`.

**Last changed:** 28 December 2026, 6:27 PM

## In my game

**The build from 28 December, 6:16 PM**, number 1 in `sync.ps1 builds`. It has everything that's in the project.

Nobody has tried these in the game yet:

- **All 15 gates can be bought again, from both sides.** Test this first. In the two builds before it, none of them could.
- The mystery box starts at a random spot, two or three doors from the start.
- Everything behind the gates from my second list of notes: the four cheeseburgers and Randy turning the power on, Catnap Acres, the slippery rink, and the lander's brown flames.

## Made, but not in my game yet

Nothing.

## Next

1. **My third playtest notes.** I'm playing now and I'll send what I find. Put each note in `docs/PLAN.md` under "Third playtest notes" as soon as it arrives, then fix them together in one build.
2. Then the later phases in `docs/PLAN.md`: a bigger quest, sound and lighting, and an online test. Ask me before starting one.

Ideas in `docs/IDEAS.txt` wait until I say so. The hash driveway is the first.

## If the gates still can't be bought

The version from 28 December, 3:23 PM has gates that work. They had two buttons each, hanging in open air on either side of the gate. `load-build` puts that version back, but its cheeseburgers can't be picked up. Then give the gates two buttons again: `tools/greybox.py`, where it says "One button for both sides".

## Good to know

- When I ask for a fix to be put in the game, that's a yes to building it. Otherwise ask me before a build.
- I'm often playing while you work. The build runs fine next to the game, and only `built-to-game` needs it closed. Tell me when, and have the copy start by itself once the game is closed.
- `AGENTS.md` in this folder is an older copy of `CLAUDE.md`, made for Codex. Git doesn't track it. Leave it alone unless I ask.
