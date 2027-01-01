# Sunnyvale (zm_dead_end_acres)

Custom Zombies map for Call of Duty: Black Ops III, built with the official Mod Tools.
Setting: Sunnyvale, the Nova Scotia trailer park from Trailer Park Boys, on a hot summer day. A fan-made map.

`docs/PLAN.md` is the current plan. Do its phases in order and stop for my OK after each one.

This project folder is separate from the game. `sync.ps1` copies files between them.
The park is called Sunnyvale everywhere players can see it. These older names stay as they are: the map `zm_dead_end_acres`, the GitHub repo `zm-dead-end-acres` and this folder, `zm-last-service`.

## Sessions

Long conversations fill up, get slow and lose details, so I work in short ones. A new session gets everything it needs from two pages that load by themselves:

@docs/STATUS.md
@docs/LESSONS.md

- **At the start,** tell me in two or three lines what's in my game, what isn't yet, and what's next. Then get going. Don't read the whole project first. `docs/LOG.md` has the history when you need it.
- **One batch per session:** one list of playtest notes, or one feature.
- **Suggest a new session** once a batch is in my game and pushed, when I bring up something unrelated, or when the conversation has been summarized to make room. One line will do: "Good moment for a new session. Type `/wrap-up`." Finish what's half done first, and don't keep repeating it.
- **Write things down as you go,** not only at the end. Change `docs/STATUS.md` after every build and every copy to my game, and put my notes in `docs/PLAN.md` as soon as I send them. A session can stop at any moment, and the next one only knows what's in the files.
- **`/wrap-up`** does the rest: the log, the lessons, the commits, and handing over to a new session.

## Where things live

| Path | What | Edit? |
|---|---|---|
| `docs/PLAN.md` | Current plan, phase by phase | When the plan changes |
| `docs/STATUS.md` | Where things stand: what's in my game, what's waiting and what's next. Under 60 lines | After every build, and when I send notes |
| `CHANGELOG.md` | Version history, for everybody who looks at the project. Its top entry is the version being made | With every change players would notice |
| `docs/LOG.md` | Work log: everything done so far, newest first | A new entry when a session wraps up |
| `docs/LESSONS.md` | How the game really works, and mistakes not to make twice | When something breaks or surprises us |
| `docs/IDEAS.txt` | My ideas for later. Add each new one here. Don't build any of them until I say so | When I give a new idea |
| `docs/BUILD.md` | Step by step: installing the tools, building, and what to test | When a step changes |
| `docs/LORE.md` | Story, characters and signs. Check every sign, line, quest step and prop against it, and flag contradictions | When the story changes |
| `docs/LAYOUT.md` | Top-down map, sizes, doors, spawns and routes | Text only. The map and tables come from `tools/layout.py` |
| `tools/layout.py` | Every size and position. Run `py tools/layout.py` after a change to check the layout and redraw it | Yes |
| `tools/routes.py` | Finds the training loops again after something has moved. `py tools/routes.py write` puts them in the layout | Yes |
| `tools/trailer_map.py` | Draws `docs/trailer-map.svg` and `.png`: a numbered address on every trailer, for talking about changes. Run it again after moving or repainting a trailer | Yes |
| `tools/scene.py`, `tools/walk.html` | The 3D version, from the planning stage. It shows the park as of 27 December. `py tools/layout.py 3d` would rebuild `docs/sunnyvale-3d.html` | Only when asked |
| `tools/greybox.py`, `tools/mapfile.py` | Turn the layout into the real map for Radiant, and check it. Run `py tools/greybox.py`, then `to-game` | Yes |
| `tools/looks.py` | What everything looks like: textures, colours, roofs, fences, trees and junk. Used by `tools/greybox.py` | Yes |
| `tools/light.py` | Everything about light: the sun, the sky, contrast, haze, sun rays, lamps and light probes. `py tools/light.py` puts the sun in the main map file | Yes |
| `tools/places.py`, `tools/setpieces.py`, `tools/grounds.py`, `tools/homes.py` | The big things: the bar and gym, burger RV and mattress ring, the garbage mountain and the rest of the Dump, the docks and camp, and the inside and signs of the newer trailers. Used by `tools/looks.py` | Yes |
| `tools/digs.py` | What the holes look like: under the shut gates, and in the floor of Julian's. Where they are comes from `GATE_SPAWNS` and `SPAWNS` in `tools/layout.py`. Used by `tools/looks.py` | Yes |
| `tools/studio.py` | J-Roc's studio: the stage, his desk, the mural and the posters. Used by `tools/looks.py` | Yes |
| `tools/store.py` | Cory and Trevor's convenience store, against the lake end of their trailer. Used by `tools/yards.py` | Yes |
| `tools/shed.py` | Bed & Beans, the cat lover's guest shed: its patched walls, its roof, and everything crammed inside. Used by `tools/places.py` | Yes |
| `tools/catnap.py` | Catnap Acres: the obstacle course, the cat rooms, the cats and their clutter. Used by `tools/looks.py` | Yes |
| `tools/yards.json` | Where every yard and island stands, so they stay put between versions. `py tools/layout.py grow field_zone` clears one area and grows it again | Through that command |
| `tools/yards.py`, `tools/clutter.py` | What fills the yards along every wall and fence, the things to run round in the open, and the small litter everywhere. Used by `tools/looks.py` | Yes |
| `tools/models.py`, `tools/paint.html` | Our own 3D models, such as the cars, and the paint and signs that go on them. All original designs | Yes |
| `tools/free_models.py` | Gets a few free models from Poly Haven and has Blender make them light enough for the game. `to-game` runs it. What it downloads and makes is in `free-models/`, which isn't on GitHub. It also reads our own Higgsfield models in `free-models/higgsfield/`, which can't be downloaded again | Yes |
| `tools/library.py` | Where the bootleg movies and thick novels lie in the trailers, and the 87 places where the novels of the secret quest can be. Their covers are in `free-models/higgsfield/`, in `covers` and `novels`, and their models in `tools/models.py`. Used by `tools/looks.py` | Yes |
| `tools/fur.py` | Draws real fur on the cats from Higgsfield, hair by hair, in the direction it grows. `py tools/fur.py again` after a change. Their files are in `free-models/higgsfield/cats/` | Yes |
| `tools/mend.py` | Repairs a Higgsfield model before `tools/free_models.py` uses it: surfaces that came inside out, torn edges, and cloth with only one side. Runs in Blender, by hand, once for each new model | Yes |
| `tools/sound.py` | Our own sounds, made from scratch with sums, such as the hum of the air conditioner on the Ice Box. `to-game` puts them in the Mod Tools | Yes |
| `tools/effects.py` | Our own effects: the lander's brown flames, its splatter and its fumes | Yes |
| `tools/video.py` | What's on the TV in Julian's: puts our own clips from `free-models/tv`, which isn't on GitHub, together as one video, with a sound for each | Yes |
| `tools/art.py` | Turns those three into files the Mod Tools can read. `sync.ps1 to-game` runs it. Nothing it makes goes on GitHub | Yes |
| `tools/fit.py`, `tools/check_scripts.py` | Checks that `to-game` runs before it sends anything: props standing where zombies walk, missing models and textures, models with a wall you can see through, and script calls that don't match the stock scripts | Yes |
| `tools/preview/` | Pictures of the map, our models and our effects without starting the game. `render.py` makes them in real light, with Blender. Each tool explains itself when you run it with nothing after it. What they make stays in the temporary folder | Yes |
| `tools/test/` | Tests that walk every route, room and doorway, try to escape the map, send zombies everywhere, train them on every loop, and look for spots where you could camp. They play the finished `blocks.map`, so run `py tools/greybox.py` first, then `powershell -ExecutionPolicy Bypass -File tools/test/run.ps1`, after every layout change | Yes |
| `.claude/skills/wrap-up/` | The `/wrap-up` command | When the routine changes |
| `reference/` | Reference images, kept off GitHub. Its README says what each one is for | README only |
| `usermap/scripts/zm/` | Our .gsc (server) and .csc (client) scripts | Yes |
| `usermap/zone_source/` | Zone file: lists what gets linked into the map | Yes |
| `map/zm_dead_end_acres.map` | Copy of the Radiant map source | Only when asked |
| `map/prefabs/` | Made by `tools/greybox.py`. `blocks.map` is what you bump into, buy and get chased by, and `looks.map` is how it looks. The main map places them, so rebuilding never touches work done in Radiant | Never by hand |
| Mod Tools folder, `share/raw/scripts/` | Stock Treyarch scripts, for reference | Never |

`sync.ps1 where` prints the game and Mod Tools folders. If a path does not match what is on disk, trust the disk and tell me.

## Syncing

Run as: `powershell -ExecutionPolicy Bypass -File sync.ps1 <action>`

| Action | When |
|---|---|
| `where` | Any time. Shows the folders it found and changes nothing |
| `import` | Once, after the template is created in the launcher |
| `from-game` | After I save in Radiant, before committing or reading the .map |
| `to-game` | After script, zone, block, look or model changes, before I build. It also makes our own art, which takes about a minute the first time |
| `map-to-game` | Only after you edited the .map and I confirm Radiant is closed |
| `build` | Instead of the Launcher's Build button. Compile (Full), Light (Low) and Link. Radiant must be closed, and Claude asks me before running it |
| `built-to-game` | After each build. Saves the version it replaces, then copies the new one to the game. The game has to be closed |
| `save-build` | Saves the version in the game and the newest build. `build` and `built-to-game` do this by themselves |
| `builds` | Lists the saved versions, newest first |
| `load-build 0.4` | Puts a saved version back in the game, by its version or its number in that list |
| `share` | Puts a zip of the version in my game in the Google Drive folder I share with my friend, replacing the last one. `built-to-game` does this by itself. The folder's path is in `share-path.txt`, which stays off GitHub |
| `release` | After pushing a version that's in my game. Gives it its own entry on the GitHub Releases page |

**After every build that finishes without errors, save it and copy it to my game, without asking.** `build` saves it in `H:\Sunnyvale builds`, in a folder named by version, date and time. Then run `built-to-game`. If the game is open, tell me to close it and copy it once it's closed. Never delete a saved version unless I ask. They stay out of this folder because each one is 2 GB.

Scripts are edited here, never in the game folder: `to-game` overwrites the game's copy.
The .map is edited in Radiant: always run `from-game` before touching it here.

## Versions

- **Every build gets a number.** The middle one goes up for something new to see or do, a third one is for fixes only, and 1.0 is the Steam Workshop release. The number can still change until the build is made.
- **`CHANGELOG.md` has the number.** Its top entry is the version being made, marked `*Being made*`. Add what players would notice as soon as it's done, in plain words. `build` stops without such an entry, fills in the date and time when it's done, and puts the number on the saved build. `built-to-game` puts it in the game's menu.
- **After each build is in my game:** commit, push, and run `release`. I've said yes to a public entry for every version. Never put a built map there, because it contains the game's own files.

## Hard rules

1. Never edit, move or delete anything in the game folder, except through `sync.ps1`.
2. Do not commit stock game scripts, assets or compiled output.
3. This is BO3 (T7) GSC. Do not use syntax or functions from WaW, BO1, BO2 or later games.
4. Before calling a stock function, find it in the Mod Tools' `share/raw/scripts/` and check its namespace and arguments. If you cannot find it, say so. Do not guess.
5. Before editing the .map file: run `from-game`, commit, and confirm Radiant is closed. Keep edits small.
6. Any new script or asset also needs an entry in the zone file. Check this every time.

## Workflow

- One feature at a time: edit, run `to-game`, I build and test in game, then commit.
- **One commit for each finished objective:** a feature, a round of my notes, or a new tool. Its guides, plan and tests go in with it, and small fixes never get a commit of their own. The first line says what was achieved, and a short list under it says what changed. That's a handful on most days, and 25 to 35 on a very big one.
- **Save as you go.** Start an objective's commit early and add every change to it with `git commit --amend`. The work is safe after each step, and it still counts as one. Once a commit is on GitHub, leave it alone and start the next.
- **Push once for each build,** after it's in my game. `/wrap-up` pushes what's left.
- Commits are in my name only: no co-author or "Generated with" lines.
- You cannot see the game. End each change with exact steps for me to test and what I should see.
- This is my first map. Say what each step does and why, and explain new terms the first time they come up.
- When I paste a compile error, find the first real error. Later ones are often knock-on errors.
- Say whether a change needs a full Compile + Light + Link or only a Link. Script-only changes normally need only a Link.

## Layout plan

| Area | Name in scripts | Role |
|---|---|---|
| Julian's | `start_zone` (from the template) | Start. Julian's trailer and driveway, a bar and gym on the deck, parked cars, and three doors out. The Pack-a-Punch starts here, and moves every round |
| Trailer Row | `row_zone` | Long lane by the lake, blocked by half a house. Three trailers to run through. Double Tap |
| Front Gate | `gate_zone` | Entrance, park sign, burger RV to circle |
| Catnap Acres, my Kittyland | `field_zone` | A cat daycare with an obstacle course to run, five cat rooms and a guest shed, round a giant can of cat food. The main spot for training zombies. Stamin-Up |
| Supervisor's Office | `office_zone` | Lahey's trailer, with a mystery box spot and Mule Kick. Lucy and Sarah's salon. A mattress ring that sells a 60-second time-out |
| The Docks | `docks_zone` | Quiet shore path. Narrow and risky. Speed Cola |
| Low Rent Lane | `lane_zone` | West half of the old Dump. A slippery hockey rink and a laundromat to run through. Randy, behind a locked door, turns the power on for four cheeseburgers. Juggernog |
| The Dump | `dump_zone` | A garbage mountain to circle, a raised trailer on crushed cars, a sleeper cab and the Back Forty |
| Lahey's Still | `still_zone` | The old pump house, without its breaker box. Second place for the Pack-a-Punch. Lander pad |
| The Campground | `camp_zone` | Clearing in the woods with a motorhome to run around. Deadshot. Third place for the Pack-a-Punch. Lander pad |

Every area has at least two ways out and a loop for training zombies. Keep it that way.
Zombies climb out of trailers you can't enter, never through the windows of ones you can. In Julian's they come up through the floor. The other trailers you can enter stay free of them.
Everyone named on the map comes from the show. Some trailers cannot be entered, but they still get detail on the outside.

## Milestones

These match the phases in `docs/PLAN.md`.

- [x] 0. GitHub
- [x] 1. Project setup
- [x] 2. Lore
- [x] 3. Layout
- [ ] 4. References
- [ ] 5. First playable test: Julian's, Trailer Row and Door 1
- [ ] 6. Rest of the park, power, perks, wall buys, mystery box
- [ ] 7. Lahey's Still, Pack-a-Punch, one simple quest
- [ ] 8. Detail, lighting, sound
- [ ] 9. Online co-op test with a friend
