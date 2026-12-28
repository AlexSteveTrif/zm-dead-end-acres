# Sunnyvale (zm_dead_end_acres)

Custom Zombies map for Call of Duty: Black Ops III, built with the official Mod Tools.
Setting: Sunnyvale, the Nova Scotia trailer park from Trailer Park Boys, in a blizzard. A fan-made map.

`docs/PLAN.md` is the current plan. Do its phases in order and stop for my OK after each one.

This project folder is separate from the game. `sync.ps1` copies files between them.
The park is called Sunnyvale everywhere players can see it. These older names stay as they are: the map `zm_dead_end_acres`, the GitHub repo `zm-dead-end-acres` and this folder, `zm-last-service`.

## Where things live

| Path | What | Edit? |
|---|---|---|
| `docs/PLAN.md` | Current plan, phase by phase | When the plan changes |
| `docs/LORE.md` | Story, characters and signs. Check every sign, line, quest step and prop against it, and flag contradictions | When the story changes |
| `docs/LAYOUT.md` | Top-down map, sizes, doors, spawns and routes | Text only. The map and tables come from `tools/layout.py` |
| `tools/layout.py` | Every size and position. Run `py tools/layout.py` after a change to check the layout and redraw it | Yes |
| `tools/walk.html` | Template for the 3D walk-through. `tools/layout.py` fills it in and saves it as `docs/start-area-3d.html` | Yes, but not the copy in `docs` |
| `reference/` | Reference images, kept off GitHub. Its README says what each one is for | README only |
| `usermap/scripts/zm/` | Our .gsc (server) and .csc (client) scripts | Yes |
| `usermap/zone_source/` | Zone file: lists what gets linked into the map | Yes |
| `map/zm_dead_end_acres.map` | Copy of the Radiant map source | Only when asked |
| Game folder, `share/raw/scripts/` | Stock Treyarch scripts, for reference | Never |

`sync.ps1` prints the game folder. If a path does not match what is on disk, trust the disk and tell me.

## Syncing

Run as: `powershell -ExecutionPolicy Bypass -File sync.ps1 <action>`

| Action | When |
|---|---|
| `import` | Once, after the template is created in the launcher |
| `from-game` | After I save in Radiant, before committing or reading the .map |
| `to-game` | After script or zone changes, before I build |
| `map-to-game` | Only after you edited the .map and I confirm Radiant is closed |

Scripts are edited here, never in the game folder: `to-game` overwrites the game's copy.
The .map is edited in Radiant: always run `from-game` before touching it here.

## Hard rules

1. Never edit, move or delete anything in the game folder, except through `sync.ps1`.
2. Do not commit stock game scripts, assets or compiled output.
3. This is BO3 (T7) GSC. Do not use syntax or functions from WaW, BO1, BO2 or later games.
4. Before calling a stock function, find it in the game's `share/raw/scripts/` and check its namespace and arguments. If you cannot find it, say so. Do not guess.
5. Before editing the .map file: run `from-game`, commit, and confirm Radiant is closed. Keep edits small.
6. Any new script or asset also needs an entry in the zone file. Check this every time.

## Workflow

- One feature at a time: edit, run `to-game`, I build and test in game, then commit.
- Commit each specific change separately. Push them together after every working step.
- Commits are in my name only: no co-author or "Generated with" lines.
- You cannot see the game. End each change with exact steps for me to test and what I should see.
- This is my first map. Say what each step does and why, and explain new terms the first time they come up.
- When I paste a compile error, find the first real error. Later ones are often knock-on errors.
- Say whether a change needs a full Compile + Light + Link or only a Link. Script-only changes normally need only a Link.

## Layout plan

| Area | Name in scripts | Role |
|---|---|---|
| Front Gate | `start_zone` (from the template) | Players start at Julian's trailer, with its deck and gravel driveway. Ricky's car is parked on one side |
| Trailer Row | `row_zone` | Tight lanes and one walk-through trailer |
| Laundromat | `laundry_zone` | Small interior, risky to hold |
| Central Green | `green_zone` | Open training area with a frozen playground |
| Propane Yard | `propane_zone` | Power switch |
| Bingo Hall | `bingo_zone` | Large late-game interior |
| Storm Cellar | `cellar_zone` | Later: Pack-a-Punch |

Main loop: Front Gate > Trailer Row > Central Green > Laundromat > Front Gate.
Propane Yard and Bingo Hall connect to Central Green.
Trailers are packed tightly. Some cannot be entered, but they still get detail on the outside.

## Milestones

These match the phases in `docs/PLAN.md`.

- [x] 0. GitHub
- [x] 1. Project setup
- [x] 2. Lore
- [ ] 3. Layout (Front Gate and Trailer Row done, other areas later)
- [ ] 4. References
- [ ] 5. First playable test: Front Gate, Trailer Row and one buyable door
- [ ] 6. Rest of the park, power, perks, wall buys, mystery box
- [ ] 7. Storm Cellar, Pack-a-Punch, one simple quest
- [ ] 8. Detail, lighting, sound
- [ ] 9. Co-op test with a friend
