# Work log

Everything done on the map so far, newest first. Sessions add an entry at the top when they wrap up.

- `docs/STATUS.md` says where things stand right now.
- `docs/PLAN.md` has my playtest notes one by one, with what was wrong and how each was fixed.
- `docs/LESSONS.md` has what went wrong along the way, so it doesn't happen again.
- `git log` has every finished objective.

**An entry has:** what I asked for, what changed, which build it went into, and what's left over. Keep it under 25 lines.

## 31 December 2026: bootleg movies, novels, coffee tables and a secret

**I asked for:** to check that everything still works after I moved the project out of OneDrive. Then funny covers for the 18 bootleg movies, movies and thick novels in the trailers, coffee tables to put them on, and a hidden quest for the Ray Gun.

**What changed**

- **The move:** everything came along, and nothing points to OneDrive anymore. `tools/mend.py` was only in a temporary folder and is in the project now.
- **38 covers from Higgsfield,** 18 movies and 20 novels, for 19 credits. All of them were spelled right the first time. It was the first time a picture I asked for ended up on something in the game.
- **Our own movie cases and thick books** in `tools/models.py`, made for free. `tools/library.py` says where they lie.
- **Eight coffee tables.** They're narrow, because 96 has to stay free between a couch and a TV.
- **The secret quest,** in `dea_novels.gsc`: 87 hiding places, 20 in use each game. I first wanted no clues at all. Then I asked for the green glow and a count, and nothing more than that.
- **`tools/preview/hiding.py`** checks that every book can be reached and seen, and finds new places. `floating.py` no longer raises false alarms about light strings.

**Build:** 0.9, with the covers, the movies and the novels. It's in my game and in my friend's folder. The tables and the quest are for 0.9.1, which isn't built, because I asked for no more builds for now.

**Left over:** nobody has tried 0.9 yet, and the quest script has never run. The top shelf in the store looked a bit pale in the pictures. The barrel grill has a gap low on its back. Three other sessions worked on the map at the same time: the TV in Julian's, the cats, and a Pack-a-Punch that moves every round. All of it is in 0.9.1.

## 30 December 2026, afternoon: a prompt for a friend's own map

**I asked for:** a prompt for a friend who uses Gemini, so he can make his own castle map with my way of working. Then small steps, because it's his first time, and the same GitHub setup as mine.

**What changed**

- **`share/Castle map prompt for Gemini.md`:** a page for him on setting up, then the instructions for Gemini. It isn't on GitHub.
- **16 small tests come first,** from making one file to placing one block in an empty room. The castle comes after that.
- **The castle is original,** with its own name, story and layout. He wanted the one from Kingdom Come: Deliverance, but that game's license doesn't allow copying its files.
- **It needs Google Antigravity.** Gemini CLI stopped working for personal accounts in June 2026.

**Build:** none. Nothing in the map changed.

**Left over:** nobody has tried the prompt in Antigravity yet.

## 30 December 2026, evening: no more camping

**I asked for:** no more sitting in the alley at Catnap Acres while every zombie comes from the front. Zombies should come through the shut gates at the back, or in the corners, like a real zombies map. Then the same for Julian's trailer, but not through the windows, and the other trailers stay as they are.

**What changed**

- **Why it happened:** the stock game picks a random spot for every zombie. In that alley, 22 of the 23 ways in came from the same side.
- **Holes under all 15 gates,** on both sides. The script closes them when the gate is bought.
- **25 more places** where zombies climb out, mostly in corners and along back fences.
- **`dea_campers.gsc`:** stay within 256 units of one spot for 12 seconds, and 60 out of 100 zombies come up within 800 units, on your own floor and where you aren't looking. No training loop is small enough to set it off.
- **Two holes in the floor of Julian's,** in the back room and in the addition.
- **`tools/test/camping.py`** counts the spots where one view covers more than 80% of the zombies, and `run.ps1` runs it. Outside they went from 3,487 to 415 of 8,272, and in Julian's from all 47 to 4. More than 15% of any area fails the test.
- `tools/digs.py` draws all of the holes.

**Build:** the gates and corners are in 0.8, at 8:13 PM. It's in my game, and nobody has tried it yet. Julian's floor is in the project, for 0.8.1.

**Left over:** I asked for 0.8.1 here by mistake and meant my other session, "Black Ops assets and Blender integration". It builds that one. Two boarded windows I had in mind for corners became spots in the ground, because a new window moves the clutter in the whole park.

## 28 December 2026, night: signs, fewer commits, and version numbers

**I asked for:** signs that aren't cut off at the edges, far fewer commits, version numbers with a history on GitHub, and then 0.5 in my game.

**What changed**

- **Every sign is whole.** The game counts 1,024 as one whole copy of any picture on a flat sheet. All 56 of ours were laid out by their own size, so they were cut off or doubled. The oil stains and tire tracks had the same mistake.
- Seven paintings stay clear of their own edges now, and about 20 signs came out from behind posts, trees, barrels and walls.
- **Checks:** `tools/greybox.py` stops if a sign is cut off, doubled, stretched, back to front, covered by a block or hung in a window. `tools/preview/signs.py` shows every sign from where a player reads it, and `tools/preview/changes.py` what's different in the map since a commit.
- **Commits:** one for each finished objective, and one push for each build.
- **Versions:** `CHANGELOG.md` has the history from 0.1 on. `sync.ps1 build` takes the number from its top entry and puts it on the saved build and in the game's menu, and `release` gives it an entry on the Releases page. `tools/test/versions.ps1` tests all of that in a pretend game folder.
- The saved builds have their numbers in their names, and 0.1 to 0.5 are on the Releases page.

**Build:** 0.5, at 7:36 PM. No errors, and it's in my game. Nobody has tried it yet.

**Left over:** the questions in `docs/STATUS.md` that are waiting for my answer.

## 28 December 2026, evening: gates, mystery box and this log

**I asked for:** a gate that can't be bought (it turned out to be all of them), no mystery box in the first area and a random start every game, and a way to start new sessions without losing anything.

**What changed**

- Every gate has a gap to look through under its top rail, and the buy button hangs in the gap. All 15 work from both sides, standing and crouching, according to a new check in `tools/greybox.py`.
- The mystery box starts at one of five spots, two or three doors from the start: Catnap Acres, the Docks, the Dump, the Campground or Low Rent Lane. It can move to Trailer Row and the office later in the game. It's never in Julian's.
- The room it left empty in Julian's has a sofa, a bookcase and a TV.
- The backs of window air conditioners no longer poke through the walls of trailers you can enter.
- The preview tools moved into `tools/preview/`, and the route finder into `tools/routes.py`. Until now they were in a temporary folder.
- New: `docs/STATUS.md`, this log, `docs/LESSONS.md` and the `/wrap-up` command.

**Build:** 0.4, at 6:16 PM. No errors, and it's in my game. Nobody has tried it yet.

## 28 December 2026, late afternoon: second playtest notes

**I asked for:** the 13 notes in `docs/PLAN.md`, under "Second playtest notes".

**What changed**

- **Bugs:** the invisible wall in Julian's, the invisible burger trailer, burgers that couldn't be picked up, signs that hung off-center, and see-through walls on the kart, the wheel arches, the boats and a few chairs.
- **The power quest was rebuilt.** The power is off at the start. Four different cheeseburgers go to Randy on Low Rent Lane, and he turns it on for everything. It never takes more than five doors.
- **The field became Catnap Acres:** a cat daycare with a tunnel, four hoops, six jumps, five cat rooms, about 140 cats and a giant can of cat food to run round.
- **The rink** has rounded corners, and all of the ice is slippery. The mats at the doors grip.
- **The lander** has brown flames, a splatter when it leaves and lands, fumes, and it fills up before it can go again.
- **Julian's** has a window on the back that you can shoot out of.
- **Saved builds:** `sync.ps1` keeps every build in a folder named by date and time, and can put one back in the game.
- **Tests:** the bots walk every doorway both ways and every room from end to end. `tools/fit.py` finds models with see-through walls.

**Builds:** 0.3 at 5:26 PM and 0.3.1 at 5:47 PM. No gate can be bought in either of them. That's what the entry above fixes.

## 28 December 2026, afternoon: first playtest notes

**I asked for:** the 17 notes in `docs/PLAN.md`, under "Playtest notes", after playing to round 25. The map was too open and too easy. It had to keep its size and get narrower, busier and more finished.

**What changed**

- Narrower gates, half a house across Trailer Row, a fallen spruce by the office, and yards along every wall and fence.
- **Low Rent Lane**, a whole new area in the west half of the Dump, with a rink (The Ice Box) and a laundromat (Suds and Snacks).
- **The Dump** got a garbage mountain to run round, a trailer up on crushed cars, a sleeper cab and the Back Forty.
- Three more trailers to run through: Tyrone's, Phil's and Marguerite's. Five of the seven perks moved indoors.
- Snack machines, six traps, the lander ride, a 60-second time-out in the mattress ring, and a cheeseburger quest.
- Zombies stopped getting stuck in windows and walking through trucks.
- Dirt trails along every loop, a lower and warmer sun, a light haze, and butterflies, leaves and dust.
- **Tests:** bots that walk, try to escape and train zombies in the finished map. New checks for props in the way, missing assets and script calls.

**Build:** 0.2, at 3:23 PM. Its gates work, but its cheeseburgers can't be picked up.

## 28 December 2026, morning: the whole park, and the first builds

- The Mod Tools were installed, and the map was made from the Launcher's Zombies template.
- The first test area was built from plain blocks, then the whole park with textures, roofs, fences, trees, signs and junk.
- The park got bigger: a campground, a larger power yard, and zombies that climb out of closed trailers.
- Our own bar and gym, guest shed, burger RV and mattress ring, and real 3D cars instead of blocky ones.
- Water that ripples and splashes, windows you can shoot out of, eight guns on walls, and no dog rounds.
- `sync.ps1 build` runs the whole build with one command.
- `docs/trailer-map.png` gives every trailer an address, and `docs/IDEAS.txt` holds ideas for later. The first one is the hash driveway.

**Build:** 0.1, the first full one without errors, finished around 11:30 AM. I played it to round 25.

## 27 December 2026: plan, story and layout

- The project, its GitHub repo, `sync.ps1` and the plan.
- The story and characters in `docs/LORE.md`, set in summer, with everybody from the show.
- The layout of the whole park in `tools/layout.py`, which draws the map in `docs/LAYOUT.md` and checks it.
- A version to walk around in a browser, with the first tests that walk, escape and train zombies.
- A reader and writer for Radiant's `.map` files, and the first area as plain blocks.
