# Build plan: Sunnyvale (zm_dead_end_acres)

A fan-made Zombies map for Black Ops III, based on Trailer Park Boys. Do the phases in order. Stop for my OK after each one.
Commit each specific change separately, with a clear message. At the end of every phase, show me `git status` and push all the commits to GitHub together.

## Goals

- Look and feel like Sunnyvale from the show, on a summer day, packed with detail and junk.
- Play like a classic Call of Duty zombies map: lots of space, at least two ways out of every area, and loops for training zombies into a line.
- Run on my PC at every stage, so I can test often and give feedback.
- Work in online co-op with a friend.
- Black Ops III only. Black Ops 1 can't load the same map, so it would have to be rebuilt there with fan-made tools.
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

- Setting: Sunnyvale, the rundown trailer park from Trailer Park Boys, in Nova Scotia, Canada. It is a hot summer afternoon.
- Outbreak: Ricky buys a drum of cattle growth formula from Sam Losco and pours it all on a field that used to be a cemetery.
- Main characters, from the show: Julian, whose trailer is the start point; Ricky, whose beat-up 1975 Chrysler New Yorker is parked in the driveway; Bubbles; and Mr. Lahey.
- Everybody else comes from the show too. No made-up characters.
- Tone: dry, warm, small-town comedy played straight.
- Characters, places and running jokes can come from the show. Write new dialogue in its style instead of copying scripts, and do not use its audio.

Include a timeline, a short bio for each character, and 10 environmental storytelling ideas.

## Phase 3: Layout

Write `docs/LAYOUT.md` with a top-down ASCII map, zone names, doors, costs, spawn points and player routes.

| Area | Zone | Role |
|---|---|---|
| Julian's | `start_zone` | Start. Julian's trailer and driveway, Ricky's car, and three doors out |
| Trailer Row | `row_zone` | Long lane by the lake, with loops around the trailers. J-Roc's studio is a shortcut |
| Front Gate | `gate_zone` | Entrance, Sunnyvale sign, Dirty Burger truck to circle |
| Bubbles' Field | `field_zone` | Biggest open space. The main spot for training zombies |
| Supervisor's Office | `office_zone` | Power switch, inside Lahey's trailer. Lucy and Sarah's salon |
| The Docks | `docks_zone` | Quiet shore path. Narrow and risky |
| The Dump | `dump_zone` | Wide gravel yard with junk to weave around. Juggernog |
| Lahey's Still | `still_zone` | Pack-a-Punch. Opens with the power |

The whole park is laid out in `docs/LAYOUT.md`.

- Follow the shape of the season 3 park in `reference/layout/trailer-row-density.webp`, and pack the trailers about as tightly.
- Some trailers cannot be entered. They still get detail on the outside.
- Use places from the show, such as Bubbles' shed, the salon and the Dirty Burger.

## Phase 4: References

Wait until I say the images are in. View each one, fill in the README table, and summarize useful proportions, materials, colors, clutter and lighting. Match the look of the park in Trailer Park Boys. The first two images are in, and notes on the show's look are in `reference/README.md`.

## Phase 5: First playable test

Build only Julian's, Trailer Row and Door 1.

1. The Mod Tools were installed on 2026-12-28. Confirm that the `zm_dead_end_acres` template exists and runs unchanged. If not, walk me through it. Then run the sync import, commit and push.
   - Steam put them in their own folder next to the game, `Call of Duty Black Ops III 455130`. So run `sync.ps1 built-to-game` after each build, or the game won't see the map.
2. Guide me through Radiant one step at a time, with exact dimensions and entity key/values.
3. Verify every function and entity against the stock scripts. Do not guess.
4. Write the zone script, sync it, and tell me which build options to tick.

The blocks, zones, spawns and Door 1 for this phase are ready in `map/prefabs/blocks.map`. `docs/BUILD.md` has the steps from here.

Test points. I play the map after each one and give feedback before we go on:

1. The unchanged template loads.
2. I can walk around a plain-block version of Julian's trailer and driveway, and the size feels right.
3. Zombies spawn at Julian's.
4. The door takes points and opens.
5. Zombies spawn in Trailer Row.

Pass test: zombies spawn at Julian's, the door takes points and opens, then zombies spawn in Trailer Row and can path through both areas.

## Later phases

Agree the details of each one with me when we get there.

- Phase 6: the rest of the park, with power, perks, wall buys and the mystery box. **Built on 28 December, waiting for its first test in the game.** After the first test I asked for a bigger, more ambitious park, no zombies through the start trailer's windows, a Pack-a-Punch in there, and the power at least three doors away.
- Phase 7: Lahey's Still, Pack-a-Punch and one simple quest.
- Phase 8: full detail pass on junk, grass, trailer interiors, lighting and sound. **Started early, on 28 December:** textures, roofs, woods, junk and furniture are in. After my second test I asked for real-looking old cars, water that splashes, windows you can shoot out of, a lot more detail, and a bar and gym, a guest shed, a burger RV and a mattress ring. Those are built as our own designs and are waiting for their first test. Still to do: sound, lighting and more inside the trailers.
- Phase 9: online co-op test. Publish the map to the Steam Workshop, where it [starts out hidden](https://steamcommunity.com/sharedfiles/filedetails/?id=3737598953). Change its visibility to Unlisted, because a hidden map can only be seen by me, and send my friend the link. We both subscribe to it, one of us hosts a private game, and the other joins.
