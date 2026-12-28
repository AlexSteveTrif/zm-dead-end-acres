# Build plan: Dead End Acres (zm_dead_end_acres)

A fan-made Zombies map for Black Ops III, based on Trailer Park Boys. Do the phases in order. Stop for my OK after each one.
Commit each specific change separately, with a clear message. At the end of every phase, show me `git status` and push all the commits to GitHub together.

## Goals

- Look and feel like a real Canadian trailer park, packed with detail.
- Run on my PC at every stage, so I can test often and give feedback.
- Work in co-op with a friend.
- Teach me as we go. This is my first map, so explain each step and each new term in plain language.

## Phase 0: GitHub

1. Check that Git and the GitHub CLI (`gh`) are installed. If not, help me install them.
2. Check `gh auth status`. If I am not signed in, tell me how to run `gh auth login` myself. Never ask me to paste a password or token into chat.
3. Check that my Git name and email are set. If not, ask me for them.
4. If this folder is not a Git repo yet, run `git init` with `main` as the branch.
5. Show me the exact list of files to be committed. No game files, compiled files or reference images.
6. After I approve: commit, create a PRIVATE GitHub repo named `zm-dead-end-acres`, and push. If a remote already exists, show it to me instead of creating another.
7. Confirm the push worked and give me the repo link.

## Phase 1: Project setup

- Check whether anything was already imported or created as `zm_last_service`. If so, tell me before changing it. Never delete game files.
- Change the map name to `zm_dead_end_acres` in CLAUDE.md and sync.ps1. Leave this folder's own name alone.
- Replace the hotel theme, layout and milestones in CLAUDE.md with this plan. Keep the hard rules and sync workflow.
- Add to CLAUDE.md: commit each specific change, and push after every working step.
- Create `reference/layout`, `reference/trailers`, `reference/props`, `reference/lighting`, `reference/textures`. Keep any reference folders and images I already made.
- Create `reference/README.md` with a table: filename, what it shows, what to use it for.
- Add image files under `reference/` to .gitignore, but track the README.
- Find my Black Ops III install and Mod Tools, checking all Steam libraries. Tell me what is missing.

## Phase 2: Lore

Write `docs/LORE.md` as the source of truth. Check all signs, dialogue, quests and props against it, and flag contradictions.

- Setting: Dead End Acres, a rundown trailer park in Nova Scotia, Canada, based directly on the one in Trailer Park Boys. It is the middle of a blizzard.
- Outbreak: the park's propane co-op bought a cheap experimental "winter blend". It leaked into the ground on bingo night.
- Main characters, from the show: Julian, whose trailer is the start point; Ricky, whose beat-up 1975 Chrysler New Yorker is parked in the driveway; Bubbles; and Mr. Lahey.
- Neighbours, original to this map:
  - Dot Kowalchuk: retired school bus driver who runs bingo like a military operation.
  - Marcel Fontaine: ex-curling champion who blames one bad stone for everything.
  - Priya Nair: travelling livestock vet, stranded by the storm.
  - Wendell Oakes: night-shift welder who distrusts the propane co-op.
- Tone: dry, warm, small-town comedy played straight.
- Characters, places and running jokes can come from the show. Write new dialogue in its style instead of copying scripts, and do not use its audio.

Include a timeline, a short bio for each character, and 10 environmental storytelling ideas.

## Phase 3: Layout

Write `docs/LAYOUT.md` with a top-down ASCII map, zone names, doors, costs, spawn points and player routes.
Do it in parts. Front Gate and Trailer Row come first. Add each other area before building it.

| Area | Zone | Role |
|---|---|---|
| Front Gate | `start_zone` | Players start at Julian's trailer, with its deck and gravel driveway. Ricky's car is parked on one side of the driveway. Mailboxes, snowed-in cars, two boarded trailers |
| Trailer Row | `row_zone` | Tight lanes and one walk-through trailer |
| Laundromat | `laundry_zone` | Small interior, risky to hold |
| Central Green | `green_zone` | Open training area with a frozen playground |
| Propane Yard | `propane_zone` | Power switch |
| Bingo Hall | `bingo_zone` | Large late-game interior |
| Storm Cellar | `cellar_zone` | Pack-a-Punch, added later |

Main loop: Front Gate > Trailer Row > Central Green > Laundromat > Front Gate.
Propane Yard and Bingo Hall connect to Central Green.

- Pack the trailers about as tightly as in `reference/layout/trailer-row-density.webp`, but keep the layout simple.
- Some trailers cannot be entered. They still get detail on the outside.
- Suggest landmarks from the show worth adding, such as Bubbles' shed.

## Phase 4: References

Wait until I say the images are in. View each one, fill in the README table, and summarize useful proportions, materials, colors, clutter and lighting. Match the look of the park in Trailer Park Boys. The first two images, Julian's trailer and the trailer density view, are already in.

## Phase 5: First playable test

Build only Front Gate, Trailer Row and one buyable door.

1. Confirm the Mod Tools are installed (they were not on 2026-12-27), and that the `zm_dead_end_acres` template exists and runs unchanged. If not, walk me through it. Then run the sync import, commit and push.
   - Check which folder the Mod Tools went into. [One guide](https://steamcommunity.com/sharedfiles/filedetails/?id=3737598953) shows them in their own folder next to the game, `Call of Duty Black Ops III 455130`. If so, update `sync.ps1` to use it and to copy the built map to where the game looks for it.
2. Guide me through Radiant one step at a time, with exact dimensions and entity key/values.
3. Verify every function and entity against the stock scripts. Do not guess.
4. Write the zone script, sync it, and tell me which build options to tick.

Test points. I play the map after each one and give feedback before we go on:

1. The unchanged template loads.
2. I can walk around a plain-block version of Julian's trailer and driveway, and the size feels right.
3. Zombies spawn at Front Gate.
4. The door takes points and opens.
5. Zombies spawn in Trailer Row.

Pass test: zombies spawn at Front Gate, the door takes points and opens, then zombies spawn in Trailer Row and can path through both areas.

## Later phases

Agree the details of each one with me when we get there.

- Phase 6: the rest of the park, with power, perks, wall buys and the mystery box.
- Phase 7: Storm Cellar, Pack-a-Punch and one simple quest.
- Phase 8: full detail pass on props, trailer interiors, snow, lighting and sound.
- Phase 9: co-op test with a friend. Check then how to share an unfinished map with them.
