# Dead End Acres (zm_dead_end_acres)

Custom Zombies map for Call of Duty: Black Ops III, built with the official Mod Tools.
Setting: the kitchen and ballroom of an abandoned grand hotel. All names, story and layout are original.

This project folder is separate from the game. `sync.ps1` copies files between them.

## Where things live

| Path | What | Edit? |
|---|---|---|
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
- You cannot see the game. End each change with exact steps for me to test and what I should see.
- When I paste a compile error, find the first real error. Later ones are often knock-on errors.
- Say whether a change needs a full Compile + Light + Link or only a Link. Script-only changes normally need only a Link.

## Layout plan

| Zone | Name in scripts | Role |
|---|---|---|
| Kitchen | `start_zone` (from the template) | Spawn room. Tight, prep islands break up sight lines |
| Service corridor | `corridor_zone` | Narrow link, risky to hold |
| Ballroom | `ballroom_zone` | Large open space for training zombies |
| Wine cellar | `cellar_zone` | Later: Pack-a-Punch |

Loop: kitchen > corridor > ballroom > kitchen, so players are not trapped once all doors are open.

## Milestones

- [ ] 1. Untouched template compiles and runs
- [ ] 2. Greybox kitchen, using template spawns
- [ ] 3. Greybox ballroom, one buyable door, zone and spawns working
- [ ] 4. Corridor and second door, completing the loop
- [ ] 5. Power, perks, wall buys, mystery box
- [ ] 6. Cellar, Pack-a-Punch, one simple quest
- [ ] 7. Detail, lighting, sound
