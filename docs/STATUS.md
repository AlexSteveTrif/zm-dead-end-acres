# Where things stand

Every session loads this page first. Keep it true and under 60 lines. What was done, and why, goes in `docs/LOG.md`.

**Last changed:** 28 December 2026, 7:00 PM

## In my game

**The build from 28 December, 6:16 PM**, number 1 in `sync.ps1 builds`. It has everything except the signs below.

Nobody has tried these in the game yet:

- **All 15 gates can be bought again, from both sides.** Test this first. In the two builds before it, none of them could.
- The mystery box starts at a random spot, two or three doors from the start.
- Everything behind the gates from my second list of notes: the four cheeseburgers and Randy turning the power on, Catnap Acres, the slippery rink, and the lander's brown flames.

## Made, but not in my game yet

**The signs, from my third list of notes.** All 56 pictures we painted were cut off or doubled in the game. They're whole now, and about 20 have moved out from behind posts, trees and walls. Every check passes, and it needs a full build.

## Next

1. **My third playtest notes.** I'm playing now and I'll send what I find. Put each note in `docs/PLAN.md` under "Third playtest notes" as soon as it arrives, then fix them together in one build.
2. Then the later phases in `docs/PLAN.md`: a bigger quest, sound and lighting, and an online test. Ask me before starting one.

Ideas in `docs/IDEAS.txt` wait until I say so. The hash driveway is the first.

Waiting for my answer:

- Versions. `CHANGELOG.md` is a draft of a version history, from 0.1 to the coming 0.5, and isn't committed yet. The plan: `sync.ps1 build` takes the number from its top entry and puts it on the saved build and in the game's menu, the README links to it, and every version gets an entry on the repo's Releases page, without a download. Do I want it like that?
- The board at the front gate says DEAD END ACRES, and so does the game's menu. The rule is that players only ever see Sunnyvale. Which one should it say?
- 225 rust and dirt streaks on the trailers have never been visible, because they face into the walls. Turning them round is one small change, in `trailer()` in `tools/looks.py`. Do I want them?

## If the gates still can't be bought

The version from 28 December, 3:23 PM has gates that work. They had two buttons each, hanging in open air on either side of the gate. `load-build` puts that version back, but its cheeseburgers can't be picked up. Then give the gates two buttons again: `tools/greybox.py`, where it says "One button for both sides".

## Good to know

- When I ask for a fix to be put in the game, that's a yes to building it. Otherwise ask me before a build.
- I'm often playing while you work. The build runs fine next to the game, and only `built-to-game` needs it closed. Tell me when, and have the copy start by itself once the game is closed.
- `AGENTS.md` in this folder is an older copy of `CLAUDE.md`, made for Codex. Git doesn't track it. Leave it alone unless I ask.
