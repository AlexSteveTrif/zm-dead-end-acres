# Where things stand

Every session loads this page first. Keep it true and under 60 lines. What was done, and why, goes in `docs/LOG.md`.

**Last changed:** 31 December 2026, 8:45 PM

## In my game

**Version 0.9.1,** built on 31 December at 8:38 PM, with the work of four sessions in it. It's in the Google Drive folder and on the Releases page too. 0.6 has the light from before 0.7, for comparing: `load-build 0.6`.

Nobody has tried these in the game yet:

- **The TV in Julian's (0.9.1)** plays my five clips (`tools/video.py`). What to test: is there a picture, is it bright enough, is there sound and does it fit the picture, and does the game stay up? If it crashes at the start of a game, the video is the first suspect: take `dea_tv.mkv` out of the map's `zone/video` folder.
- **The secret quest (0.9.1):** find the 20 green glowing novels, and buy the Ray Gun behind Marguerite's bookcase for 5,000. To test it fast, type `set dea_novels 1` in the console in the menu, and one book is enough. Does taking a book work, does the count show, does the bookcase slide, can you hear it from far away, does the Ray Gun hang straight, and can it be bought? The script has never run in the game.
- **One Pack-a-Punch that moves every round (0.9.1),** between Julian's, the campground (beside the camp kitchen) and Lahey's still. Is it in Julian's in round 1, and gone in round 2? Is it in only one of the three places, and does it work there? Can you walk through the two empty spots, or is there an invisible block? Put a gun in just before a round ends: it should wait until you've taken the gun. Does its hum stop where it left?
- **Realistic cats (0.9.1):** twelve new ones in place of the ten homemade ones, on the same 148 spots. What to test, mostly in Catnap Acres: do they look like cats up close, is any of them pink, black or too shiny, does a tail stick through a wall, and does the game still run smoothly? They have 5,000 triangles each instead of 2,000, but get lighter further away, which the old ones didn't. The curled-up one has hardly any stripes on its back.
- **Coffee tables (0.9.1)** in front of the couches, and no movies or novels on the floor. Does anybody get stuck on a table, and is there still room to run past?
- **Movies and novels (0.9).** Real covers on the 18 movies in Cory and Trevor's store, and 60 movies and thick novels around the trailers. Can I read them, or are they too small or too dark? Is the top shelf in the store too bright?
- **No camping (0.8.1).** Zombies come up through two holes in the floor of Julian's, and dig in under every shut gate, on both sides, behind anybody who stays put for 12 seconds. Do they get out without getting stuck, are they in the way at Pack-a-Punch, do the holes stop when the gate is bought, and is 12 seconds right? The numbers are at the top of `dea_campers.gsc`.
- **Cars, pickups, a camper van, the store, J-Roc's studio and the grills (0.8.1).** Does anybody get stuck on them? Do the bumpers shine, or are they black? Is it light enough in the store and the studio? The lawn chair should have stripes on both sides, and the lawnmower no hole in its front fender. Is the hum of the air conditioner on the Ice Box the right loudness, without a click?
- **Everything from my list that needed no Higgsfield (0.8),** such as the wrecked living room, the cat lover's shed, the barbecue yard, picket fences and tire swings. Are the fire and smoke on Trailer Row the right size and direction? My pictures can't show effects.
- **New light (0.7).** Is anything too dark or too bright, inside or out? Are there hard edges where two probes meet? Is the bright spot in the clouds where the sun is?
- **Better props (0.6).** The Dump, the gnomes near the mattress ring, the bar and the start trailer.
- **All 15 gates can be bought, from both sides.** I got into Catnap Acres, so some of them work. Is there one that doesn't? In 0.3 and 0.3.1, none of them could. **Signs (0.5)** show their whole picture, with nothing in front. LAST ROUND is there once, with BAR + GYM under it, and TONIGHT has five lines. There are tire tracks on the lanes and oil stains under the cars. The mystery box starts at a random spot, two or three doors from the start, and the version number is after the map's name in the menu.
- Everything behind the gates from my second list of notes: the four cheeseburgers and Randy turning the power on, Catnap Acres, the slippery rink, and the lander's brown flames.
- Everywhere: is anything pink or black, does anything float, and does the game still run smoothly?

## Made, but not in my game yet

Nothing. Everything that's finished is in 0.9.1. Ask me before the next build.

## Next

1. **What I think of 0.9.1,** first of all whether it starts and the TV works. Then 0.9 and 0.8.1, with all the models from my list.
2. **What I think of 0.6 and 0.7.** After that, a build with Light on Medium and more inside the trailers.
3. Then the later phases in `docs/PLAN.md`: a bigger quest, sound, and an online test. Ask me before starting one.

Ideas in `docs/IDEAS.txt` wait until I say so. The hash driveway is the only one that hasn't been started.

Waiting for my answer:

- The board at the front gate says DEAD END ACRES, and so does the game's menu. The rule is that players only ever see Sunnyvale. Which one should it say?
- Do I want the commit rule in a settings file that all my projects read, for games I make later?
- 225 rust and dirt streaks on the trailers have never been visible, because they face into the walls. Turning them round is one small change, in `trailer()` in `tools/looks.py`. Do I want them?

## If the gates still can't be bought

Version 0.2 has gates that work. They had two buttons each, hanging in open air on either side of the gate. `load-build 0.2` puts it back, but its cheeseburgers can't be picked up. Then give the gates two buttons again: `tools/greybox.py`, where it says "One button for both sides".

## Good to know

- Higgsfield: a whole job under 75 credits needs no asking, as long as more than 200 stay in the account. Above that, tell me the price and wait for my yes.
- When I ask for a fix to be put in the game, that's a yes to building it. Otherwise ask me before a build.
- The barrel grill in the barbecue yard has a thin gap low on its back, where you can see through it. `tools/mend.py` doesn't close it.
- A build is 3.7 GB by now, and each new version is a bit bigger than the last. All of them are kept in `H:\Sunnyvale builds`, and that drive had 166 GB free on 31 December.
- I'm often playing while you work. The build runs fine next to the game, and only `built-to-game` needs it closed. Tell me when, and have the copy start by itself once the game is closed.
- `built-to-game` also puts `Sunnyvale.zip` in the Google Drive folder I share with my friend. Version 0.9.1 went there on 31 December. If it says `NOT SHARED`, start Google Drive and run `sync.ps1 share`.
- `share/` has a package about the map for my friend, and `Castle map prompt for Gemini.md`, which helps a friend start his own castle map with Gemini. `AGENTS.md` is an older copy of `CLAUDE.md`, made for Codex. Git doesn't track any of these. Leave them alone unless I ask.
