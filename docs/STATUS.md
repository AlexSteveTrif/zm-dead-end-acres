# Where things stand

Every session loads this page first. Keep it true and under 60 lines. What was done, and why, goes in `docs/LOG.md`.

**Last changed:** 30 December 2026, 8:55 PM

## In my game

**Version 0.8,** built on 30 December at 8:13 PM. It's in the Google Drive folder and on the Releases page too. 0.6 has the light from before 0.7, for comparing: `load-build 0.6`.

Nobody has tried these in the game yet:

- **No more camping behind a shut gate.** Zombies dig in under every one, on both sides, and come up behind anybody who stays put for 12 seconds. Do they get out of the holes without getting stuck, do the holes stop when the gate is bought, and is 12 seconds right? Both numbers are at the top of `dea_campers.gsc`.
- Everything on my list that needs no Higgsfield models: the burning pickup, the wrecked living room, the two toilets, the cat lover's shed, picket fences, tire swings, the couch on the lawn, the pallet fence, garbage cans, lattice, hub caps, the barbecue yard, the cart corner, picnic tables, the toolbox mailbox and the insulation.
- The lawnmower from Higgsfield, twice: on the entrance road and behind the supervisor's office.
- **Fire and smoke on Trailer Row (0.8).** Are the size and direction right? My pictures can't show effects. And does it still run smoothly there and in the shed.
- Nothing should float anymore (0.8).
- **New light (0.7).** The sun from the south-west, 92 light probes, lamps that work, contrast and brighter paint. Is anything too dark or too bright, inside or out? Are there hard edges where two probes meet? Is the bright spot in the clouds where the sun is?
- **Better props (0.6).** The Dump, the gnomes near the mattress ring, the bar and the start trailer. Is anything pink or black, does anything float, and does the game still run as smoothly?
- **All 15 gates can be bought, from both sides.** I got into Catnap Acres, so some of them work. Is there one that doesn't? In 0.3 and 0.3.1, none of them could.
- **Every sign shows its whole picture,** with nothing in front of it. LAST ROUND is on its board once, with BAR + GYM under it, and TONIGHT has five lines. There are also tire tracks on the lanes and single oil stains under the cars, which didn't show up before.
- The mystery box starts at a random spot, two or three doors from the start.
- The version number after the map's name in the game's menu.
- Everything behind the gates from my second list of notes: the four cheeseburgers and Randy turning the power on, Catnap Acres, the slippery rink, and the lander's brown flames.

## Made, but not in my game yet

**Version 0.8.1.** It needs a full build: Compile, Light and Link.

- **No camping in Julian's.** Zombies come up through two holes in the floor of Julian's. Do they get out without getting stuck, and are they in the way at Pack-a-Punch?
- **Two new cars outside Julian's, a red convertible on the entrance road,** and Cory and Trevor's convenience store by the lake path. Does anybody get stuck on them? Do the bumpers shine, or are they black? Is it light enough in the store to read the movies from the counter?
- The air conditioner on the Ice Box hums. It's silent in 0.8. Is it the right loudness, and does it loop without a click?

## Next

1. **The rest of the Higgsfield models:** three grills, a welding mask, boom box, cooler, pet carrier, folding lawn chair and camper van. That's about 194 credits, so I have to say yes first.
2. **What I think of 0.6 and 0.7.** After that, a build with Light on Medium, more inside the trailers, and maybe the cats.
3. Then the later phases in `docs/PLAN.md`: a bigger quest, sound, and an online test. Ask me before starting one.

Ideas in `docs/IDEAS.txt` wait until I say so. The hash driveway is the first.

Waiting for my answer:

- The board at the front gate says DEAD END ACRES, and so does the game's menu. The rule is that players only ever see Sunnyvale. Which one should it say?
- Do I want the commit rule in a settings file that all my projects read, for games I make later?
- 225 rust and dirt streaks on the trailers have never been visible, because they face into the walls. Turning them round is one small change, in `trailer()` in `tools/looks.py`. Do I want them?

## If the gates still can't be bought

Version 0.2 has gates that work. They had two buttons each, hanging in open air on either side of the gate. `load-build 0.2` puts it back, but its cheeseburgers can't be picked up. Then give the gates two buttons again: `tools/greybox.py`, where it says "One button for both sides".

## Good to know

- Higgsfield: a whole job under 75 credits needs no asking, as long as more than 200 stay in the account. Above that, tell me the price and wait for my yes.
- When I ask for a fix to be put in the game, that's a yes to building it. Otherwise ask me before a build.
- I'm often playing while you work. The build runs fine next to the game, and only `built-to-game` needs it closed. Tell me when, and have the copy start by itself once the game is closed.
- `built-to-game` also puts `Sunnyvale.zip` in the Google Drive folder I share with my friend. Version 0.5 went there on 30 December. If it says `NOT SHARED`, start Google Drive and run `sync.ps1 share`.
- `share/` has a package about the map for my friend, and `Castle map prompt for Gemini.md`, which helps a friend start his own castle map with Gemini. Git doesn't track any of it. Leave it alone unless I ask.
- `AGENTS.md` in this folder is an older copy of `CLAUDE.md`, made for Codex. Git doesn't track it. Leave it alone unless I ask.
