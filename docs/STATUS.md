# Where things stand

Every session loads this page first. Keep it true and under 60 lines. What was done, and why, goes in `docs/LOG.md`.

**Last changed:** 30 December 2026, 4:10 PM

## In my game

**Version 0.5,** built on 28 December at 7:36 PM.

Nobody has tried these in the game yet:

- **All 15 gates can be bought, from both sides.** Test this first. In 0.3 and 0.3.1, none of them could.
- **Every sign shows its whole picture,** with nothing in front of it. LAST ROUND is on its board once, with BAR + GYM under it, and TONIGHT has five lines. There are also tire tracks on the lanes and single oil stains under the cars, which didn't show up before.
- The mystery box starts at a random spot, two or three doors from the start.
- The version number after the map's name in the game's menu.
- Everything behind the gates from my second list of notes: the four cheeseburgers and Randy turning the power on, Catnap Acres, the slippery rink, and the lander's brown flames.

## Made, but not in my game yet

Two versions, each in a commit of its own and checked. They need a build, and Claude asks me first. Build 0.6 from its own commit, "Swap homemade junk for real props", and then 0.7, so I can compare them.

**Version 0.6: better props.**

- Real garbage bags, over 100 new kinds of junk, burnt-out wrecks, a better garbage mountain, and five free models.
- Look at the Dump first, then the gnomes near the mattress ring, the bar and the start trailer. Is anything pink or black, does anything float, and does the game still run as smoothly?

**Version 0.7: better light.** The sun from the south-west, 92 light probes, lamps that work, contrast and brighter paint. The main map file changed too, so it needs `map-to-game` before the build, with Radiant closed.

- Is anything too dark or too bright, inside or out? Are there hard edges in the light where two probes meet? Is the bright spot in the clouds where the sun is?

## Next

1. **What I think of 0.6 and 0.7.** After that, a build with Light on Medium, more inside the trailers, and maybe the cats.
2. **My notes from playing 0.5.** Put each one in `docs/PLAN.md` as soon as it arrives, under a new heading, "Fourth playtest notes". Then fix them together in the next version, which needs an entry of its own at the top of `CHANGELOG.md`.
3. Then the later phases in `docs/PLAN.md`: a bigger quest, sound, and an online test. Ask me before starting one.

Ideas in `docs/IDEAS.txt` wait until I say so. The hash driveway is the first.

Waiting for my answer:

- The board at the front gate says DEAD END ACRES, and so does the game's menu. The rule is that players only ever see Sunnyvale. Which one should it say?
- Do I want the commit rule in a settings file that all my projects read, for games I make later?
- 225 rust and dirt streaks on the trailers have never been visible, because they face into the walls. Turning them round is one small change, in `trailer()` in `tools/looks.py`. Do I want them?

## If the gates still can't be bought

Version 0.2 has gates that work. They had two buttons each, hanging in open air on either side of the gate. `load-build 0.2` puts it back, but its cheeseburgers can't be picked up. Then give the gates two buttons again: `tools/greybox.py`, where it says "One button for both sides".

## Good to know

- When I ask for a fix to be put in the game, that's a yes to building it. Otherwise ask me before a build.
- I'm often playing while you work. The build runs fine next to the game, and only `built-to-game` needs it closed. Tell me when, and have the copy start by itself once the game is closed.
- `built-to-game` also puts `Sunnyvale.zip` in the Google Drive folder I share with my friend. Version 0.5 went there on 30 December. If it says `NOT SHARED`, start Google Drive and run `sync.ps1 share`.
- `share/` has a package about the map for my friend, from another session. Git doesn't track it. Leave it alone unless I ask.
- `AGENTS.md` in this folder is an older copy of `CLAUDE.md`, made for Codex. Git doesn't track it. Leave it alone unless I ask.
