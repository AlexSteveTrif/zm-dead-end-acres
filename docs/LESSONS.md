# Lessons

What we found out the hard way. Every session reads this page before it starts, so keep it short.
Add a line when something breaks, or when the game turns out to work differently than expected: what happened, then the rule.

## How the game works

- **Buttons.** The game only lets you use a buy button if you can see its middle from about 128 units away or less. Anything solid in between blocks it. The invisible `clip` texture doesn't. Buttons inside a gate, a table or the ground never work, and that broke all the gates once and all the cheeseburgers once. `dea_button::make(floor, radius)` hangs one in open air. The gap under a gate's top rail (`SLOT` in `tools/looks.py`) has to stay empty.
- **Signs and stains.** On a flat sheet, 1,024 is one whole copy of any picture, whatever its size in dots. Laying them out by their own size cut off all 56 of our pictures. `s.whole()` takes care of it: across and down go from 0 to 1.
- **Names.** Two models with the same name: the game draws one of them in both places. That's how the burger trailer went missing.
- **Mystery box.** Treyarch's script shuffles the spots, then starts at the first one with `start_chest` in its name. Every spot needs its own name, and a `<name>_zbarrier` to go with it.
- **Pack-a-Punch.** Treyarch's script gives every machine the same name, and then looks its own one up by that name, so it's only sure to work with one. `dea_pack.gsc` gives each its own, in `level.pack_a_punch.custom_power_think`, which the script asks before anything else. Its "leaving" state needs an animation that the Mod Tools' machine doesn't have. "hidden" and "arriving" work without it.
- **Where zombies come out.** The stock game picks any spot in the areas that are switched on, completely at random. `level.zm_custom_spawn_location_selection` decides it instead, and `is_enabled = false` on a spot switches it off. Both are in `dea_campers.gsc`. A spot in a trailer needs the height of its floor (`"floor"` in `SPAWNS`), and one on a deck or a landing never works. A spot close by can still be behind a wall, so the script looks for one on your own floor first.
- **Scripts.** Everything a script asks for has to be packed with the map, or the map won't start ("Error linking script"). `tools/check_scripts.py` looks for that.
- **Stock props.** Some point to physics settings or pictures that don't exist, which gives red errors in the build. `tools/fit.py` finds them.
- **Round blocks.** "Convex hull has too many vertices" at Compile comes from round blocks that touch exactly, like a lid lying on a can. Leave a gap of 0.2.
- **Colour numbers** (`colorTint`) work like a paint program's: 0.5 is halfway between black and white on the screen. Treyarch keeps every colour between .157 and .933. We designed ours as if they were amounts of light, so the game shows them much darker than we planned.
- **Bumps** (`_n` pictures) count from the top of the picture down, like DirectX. Ours were upside down until 0.6.
- **Shine** (`glossRange`) is in powers of two, from 0 to 17. `"$spec_simple"` is right for everything but bare metal, which needs `lit_advanced` and a mask. The Mod Tools' own guides are in `docs_modtools`, and `pdftotext` reads them.
- **Light** is in `tools/light.py`, with the reasons. Treyarch's own recipe is in the Mod Tools: `map_source/_prefabs/mp/mp_combine/mp_combine_light.map` and the guides in `docs_modtools`. Everything counts in stops, where one more is twice as bright. Lamps have to be close to the sun's number or they do nothing, and the range the picture may brighten in (`evmin` to `evmax`) has to stay about 2 stops wide.
- **Turning the sun** means turning the sky with it: `skyRotation` goes down by as much as `yaw` goes up.
- **Treyarch's models in our colours:** a new entry with their settings and a `skinOverride`, like `REPAINTED` in `tools/models.py`. It keeps their shape, their bumps and their lighter versions for far away.
- **Models from Higgsfield** come in through `Free(file=...)` in `tools/free_models.py`. For a car: one picture, two more made from it (from the back corner and straight from the side), and then `meshy_v7_1_multi_image_to_3d`, with `symmetry_mode` off when its two sides differ. It calls dark paint bare metal, which turned all the chrome black, so our tool only counts light grey parts as metal. Thin things, such as sticks and wires, we make ourselves. Some of its surfaces come inside out, and the game shows those as holes: `tools/mend.py` turns them round and gives thin cloth a back side. Its first lines say how to run it. Save the result as `<name>_mended.glb`, and look at it from behind too: the lawn chair had no backrest from there.
- **Animals from Higgsfield** work well with its cheapest engine, `hyper3d_rodin_v2_5_fast_image_to_3d`: 3 credits, with tier `Gen-2.5-Low`, PBR and 10K Triangle. Give it two pictures at 1 credit each, one from the front corner and one made from it from the back. It gives whole bodies without tears, but paints no hairs, so they look like china until `tools/fur.py` has been over them. Take the pictures from the animal's own height: from above, a curled-up cat came out as a ball on its edge.
- **Pictures from Higgsfield,** such as covers and posters: ask for one flat picture with the exact words in quotes and nothing else written on it. All 38 came back spelled right, at half a credit each. Put them in a folder in `free-models/higgsfield`, numbered, and name that folder in `COVERS` in `tools/models.py`. `tools/paint.html` then puts them together on one big picture, which costs the game less than many small ones. They aren't on GitHub.
- **Sounds** that never stop are loopers: a `script_struct` with `script_label` "looper". The sound itself needs a line in `dea_aliases.csv`, and that list has to be in the map's `.szc` file. `tools/sound.py` does all of it. The list needs every column, also the empty ones: with one missing, the game turns the whole list away and the build still says done. Look for `ERROR` in `build.log`.
- **Things a script moves,** such as Marguerite's bookcase, are a `script_model` that `tools/greybox.py` makes. The invisible wall round it stays where it is, so its box in the layout also covers the place it moves to.
- **Effects** (`.efx`) are plain text. Z is up. Glowing pictures can't look brown. The ones with `lit` in their name can.
- **Videos** on a screen: the texture `dea_tv_screen` shows whatever `VideoStart` plays, one video at a time in the whole map. The file isn't packed in the map. It goes in `zone/video` beside it, as an .mkv with H.264, 30 pictures a second and no sound, made like the game's own, because others are known to crash it. `tools/video.py` does all of that. Not tried in the game yet.
- **Model walls.** Our own models are only visible from the outside of each face. A tub or a boat needs faces on the inside too.
- **The game holds on to the map's files** the whole time it runs. Copying a build needs it closed.

## Building

- The order is always the same, and each step stops if something is wrong:

  | Step | Takes about |
  |---|---|
  | `py tools/layout.py`, then `py tools/greybox.py` | 30 seconds |
  | `tools/test/run.ps1` | 30 seconds |
  | `sync.ps1 to-game` | 30 seconds |
  | `sync.ps1 build`, which also saves the version | 5 minutes |
  | `sync.ps1 built-to-game`, with the game closed | 1 minute |
  | Commit, push, then `sync.ps1 release` | 1 minute |

- I'm often playing while you work. Run anything heavy at low priority, and one heavy thing at a time: `(Get-Process -Id $PID).PriorityClass = 'BelowNormal'` before it, in PowerShell.
- Link always ends with a complaint about spaces in the folder's name. It's harmless. What counts is that it says `done`.
- After a build, `usermaps/zm_dead_end_acres/zone_source/all/assetlist/zm_dead_end_acres.csv` in the Mod Tools folder lists everything that was packed. Use it to check that something new is really in there.
- Pushing needs `git -c http.postBuffer=209715200 push origin main`, because the map files are big.
- Other sessions work in this folder at the same time. If `git status` shows changes that aren't yours, find out who made them with `ListAgents`, agree on who edits what and who builds with `SendMessage`, and commit your own files by name. In files you share, change single lines. Whoever commits last runs `py tools/greybox.py` again, because the maps come from everybody's files. A git worktree in the temporary folder keeps half-finished work apart.
- Other sessions push from this folder too. Before you amend a commit, run `git fetch` and check that it isn't on GitHub yet. One already was, so the next one went up unfinished.
- Changes to `sync.ps1` get tried in a pretend game folder first, with `tools/test/versions.ps1`. That found two builds in the same minute being mixed up.
- Secrets only get a hint in `CHANGELOG.md`, because it becomes the public release page, and my friend reads it.
- `py tools/layout.py` can mark `docs/LAYOUT.md` and the map picture as changed when only their line endings are. If `git diff` shows nothing, put them back with `git checkout`.
- The README and `docs/BUILD.md` also get changed from other sessions. Run `git fetch` and read them again before editing.

## Checking

- **"Finished" isn't "passed".** Read what a check printed, and its exit code. The tests once crashed for hours without anybody noticing, and a build once "completed" that had failed at Compile.
- **The previews can share our mistakes.** They drew every sign whole while the game cut them all off, because they used the same wrong rule. When I send a screenshot, first draw the same spot and make the preview show the same fault. Only then can it judge the fix.
- **Give a pile its own shuffle.** The whole park shares one, so taking one thing more or less out of it moves things everywhere. Lists have to keep their length, `MIXED` in `tools/looks.py` picks by the spot, and anything extra gets a `random.Random("its own name")`.
- **Nothing may float.** `tools/preview/floating.py` finds what does, how far it has to drop, and the line of code that made it. Run it after every change to the props. How tall a prop is says nothing about how high its top is at one spot: a washing machine's knobs are 7 inches above its lid.
- **To swap one thing for another without moving the rest,** let the old one use up its shuffle where nobody sees it: `pretend()` in `tools/yards.py`. Give the new one its own with `Unseen`. The list of gone and new things from `changes.py` should only have what you meant to change.
- **Try a new check on the old mistake.** Put the bug back in a copy and see if the check finds it. The first test for invisible walls didn't.
- **New zombie windows move the whole park,** because every part of the looks keeps clear of them and that uses up the shared shuffle. Spots in the ground move nothing.
- **`floating.py` measures at random points,** so something that only just touches can fail once and pass the next time. Run it again before looking for a cause.
- **When something players use gets moved, check how it's used, not only how it looks.** The gates broke because their buttons were moved to look tidier. `tools/preview/changes.py` shows that nothing else moved along with it.
- **Furniture puts things out of reach.** Everything indoors stands in an invisible box up to the ceiling, and you can use something from about 52 away. A table in front of a couch put the couch too far. `tools/preview/hiding.py` checks the novels of the secret quest: run it after moving anything near one.
- **None of the checks can see the game.** Say so, and say exactly what to test and what I should see.
- **Save after every change,** by adding it to the objective's own commit (`git commit --amend`) until that's on GitHub. Splitting a pile of changes into commits afterwards once cut a function in half.

## Pictures of the map

Look at every new thing from a player's height before it's built, from both sides:

```powershell
py tools/preview/shots.py gate "-1000,640,60,180,-2" "-1410,640,60,0,-2"
```

The first time takes a few minutes, after a change to the map about 30 seconds, and otherwise 5. **`tools/preview/render.py` takes the same views in real light,** with Treyarch's own sky, about half a minute each. It matched a screenshot from the game closely, so use it to judge how anything looks. `render.py props` shows things up close. `tools/preview/signs.py` shows every sign from where a player reads it, `closeup.py` our models up close, `flames.py` our effects and `plan.py` the layout from above. `stock.py find barrel` lists the props the Mod Tools have. Each one explains itself when you run it without anything after it.

## Design rules I've given

- The map keeps its size, and every area keeps its outer edges. Make it busier inside them.
- No open areas. Give people something to run round, with at least two ways out.
- Every car, place, sign, cat and person we add is our own design, with its own name, shape and colours, and never a copy from the show or a real brand.
- Since 30 December, props should look real, so they can also be Treyarch's or free models that anybody may use (CC0). Paint out real brand names, and never take anything from other Call of Duty games. Keep how full the park is, and how it plays.
- The hash driveway slows everybody down. It never speeds anyone up. It's an idea for later.
