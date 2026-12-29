# Work log

Everything done on the map so far, newest first. Sessions add an entry at the top when they wrap up.

- `docs/STATUS.md` says where things stand right now.
- `docs/PLAN.md` has my playtest notes one by one, with what was wrong and how each was fixed.
- `docs/LESSONS.md` has what went wrong along the way, so it doesn't happen again.
- `git log` has every finished objective.

**An entry has:** what I asked for, what changed, which build it went into, and what's left over. Keep it under 25 lines.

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
