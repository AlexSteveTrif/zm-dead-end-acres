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
| Catnap Acres, once Bubbles' Field | `field_zone` | Biggest open space. The main spot for training zombies |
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

## Playtest notes, 28 December

I played the full park to round 25 and liked it. These are the changes I asked for, and how each one gets built. Tick each one when it is in the map and has passed its checks.

**All of it was in the version I played next.** Three more came out of the building: the middle of the rink is slippery, there's a dirt trail along every loop, and the sun is lower and warmer.

**The rule for all of it:** the map keeps its size. Every area keeps its outer edges. It should feel narrower, busier and more finished, closer to a big-budget game, and be harder.

| | My note | How it gets built |
|---|---|---|
| [x] | Too wide open and too easy | Narrower gates, parked cars, junk and yards along every wall. Paths are mostly 100 to 200 units wide, and no lane runs straight from end to end |
| [x] | Block parts of the road, so you go round or through a trailer | Half a house stuck across Trailer Row, and a fallen spruce across the lane by the office |
| [x] | More refinement | Effects, better light, fog, decals, and nothing left bare |
| [x] | 1. A black car, a cart and more traffic in the driveway | A black coupe, a bathtub kart, and cars that never made it out |
| [x] | 2. A hockey rink inside a trailer, with fish in the ice | The Ice Box, on the new lane |
| [x] | 3. Zombies walk through things | Fix the two trucks that sat beside their blocks. Anything taller than a knee gets a block, and a check makes sure |
| [x] | 4. Perks inside trailers | Five of the seven go inside |
| [x] | 5. More guest sheds, with open doors, like a resort | Bed & Beans grows into six sheds round a front desk, a hot tub and a giant bean can |
| [x] | 6. Zombies get stuck coming out of trailers | Three windows had furniture or chairs in front of them. Clear them, widen every doorway and add landings |
| [x] | 7. A ride from one side of the map to the other | The Loo-nar Lander, an outhouse with rockets |
| [x] | 8. One hockey net is backwards, and the pool looks bottomless | Turn the net. The pool water was a mirror, so give it a floor you can see |
| [x] | 9. Trailers with doors you can use, and vending machines in some | Tyrone's, Phil's and Marguerite's open up, plus two on the new lane |
| [x] | 10. A backyard hangout at the Dump | The Back Forty |
| [x] | 11. Another lane with more trailers | Low Rent Lane, in the west half of the Dump, so no edge has to move |
| [x] | 12. Pay 2,000 to be safe in the wrestling ring for 60 seconds | A time-out you buy at the ring. The crowd waits outside the ropes |
| [x] | 13. Four cheeseburgers to unlock Pack-a-Punch | After the power is on, find four hidden burgers and feed the man who has the fuse |
| [x] | 14. Traps in doors and around the park | Electric gateways and a grease fire, bought with points once the power is on |
| [x] | 15. Something big to run round in every area, like a huge pile of garbage at the Dump | A detailed garbage mountain, taller than the trailers. The other areas have cars, boats, sheds and a giant bean can |
| [x] | 16. A raised trailer at the Dump, packed with garbage bags and dumped cars | High Rent stands on crushed cars, with stairs at both ends. Bags and stacked cars fill the edges |
| [x] | 17. A truck's sleeper cab somebody lives in | The Long Nap, on an island of its own at the Dump |

New places, cars and people in this list are our own designs, with their own names, shapes and colours.

## Second playtest notes, 28 December

I played the version above and sent these. **All of them are built and have passed their checks.** Most are still waiting for their first test, because the gates in the two builds after this list couldn't be bought.

| | My note | What was wrong, and how it's fixed |
|---|---|---|
| [x] | An invisible wall in Julian's trailer, between the two rooms with the mystery box | A yard of plants had grown under the floor, and its block came up through the room. It's gone, nothing can grow inside a trailer any more, and a new test walks every room from end to end |
| [x] | Some gates can only be bought from one side | Each gate had two buttons, one off to each side. Now it has one in the middle. That went wrong at first, see the third list. Door 14 was one-way on purpose, and isn't any more |
| [x] | The burger trailer is invisible | A cheeseburger model had the same name, so the game drew that in its place. The trailer is back, and solid |
| [x] | The power is off at the start. Four different cheeseburgers, five doors at most, bring them to Randy | Rebuilt that way. The hints name the areas to look in |
| [x] | The cheeseburgers can't be picked up | The game only lets you use a button if you can see its middle, and ours were buried under the tables. Every button now hangs in open air, and holding the use button close to a burger works as well |
| [x] | Make sure there are only four cheeseburgers | The fifth was the one drawn in place of the burger trailer. Building stops now if one is ever placed as scenery |
| [x] | A rounder rink, and slippery ice | Rounded corners with curved boards, and all of the ice is slippery. The mats at the doors grip |
| [x] | Turn Bubbles' Field into a kitty land with obstacles | Catnap Acres: a cat daycare with a tunnel, four hoops, six jumps, five cat rooms and about 140 cats |
| [x] | A window on the back of Julian's, next to the mystery box | It looks over the fence at the street hockey. Zombies can't use it |
| [x] | You can see through the wall of the bathtub kart | Its lining was inside out. So were the wheel arches of every car, and a few boats and chairs. A new check looks at every model from all sides |
| [x] | Signs that are off-center | The price on six of the gates sat beside a brace in the middle. Every price is on a board in the middle now, and seven other signs have been moved |
| [x] | Save every build by date and time, so I can load an old one | `sync.ps1` keeps each build in `H:\Sunnyvale builds`, and `load-build` puts one back in the game |
| [x] | Brown flames on the lander, and a funnier message while it waits | Brown flames from all three boosters, a splatter when it leaves and lands, and it fills up before it can go again |

## Third playtest notes, 28 December

My notes from playing 0.3.1 and 0.4. **All three are in version 0.5, waiting for their first test in the game.**

| | My note | What was wrong, and how it's fixed |
|---|---|---|
| [x] | The 750 gate behind the hockey nets can't be bought, and then none of the gates near the start | None of the 15 gates could be. The game only sells you something if you can see the middle of its button, and moving the button to the middle of each gate put it inside the metal. Every gate has a gap to look through now, and the button hangs in it. A new check looks at every gate from both sides |
| [x] | No mystery box in the first area. Two or three doors away, and somewhere else every game | It starts at one of five spots, picked at random. Julian's spot is gone, with a sofa in its place |
| [x] | Signs are still cut off at the edges. LAST ROUND is on its board twice, and half of TONIGHT is missing from the chalkboard | Every picture we painted had this, 56 in all. We laid each one out by its own size, and the game counts 1,024 as one whole copy of any picture. They're whole now, and so are the oil stains and tire tracks, which had the same mistake. Seven signs also had artwork running off their own edge, and about 20 were partly behind something: a post, a tree, a barrel, a wall. Those have moved. The build stops now if a sign is ever cut off or covered by a block |

## Making it look real, 30 December

**The props are in version 0.6 and the light is in 0.7. Both are waiting for their first test in the game.** I love the layout, the gameplay and how full the park is. Those stay. What's in it should look more like a real map. At most C$20 a month, and free things first.

| | My note | What's being done |
|---|---|---|
| [x] | Too much of what's on the map looks hand drawn. Use Blender and free models | Blender 5.3 is on the PC. Five free models from Poly Haven went in first, as a test: the gnomes, the plastic chairs, the TVs, the sofa in three trailers and a covered car by the bar, where the rusty pickup was. `tools/free_models.py` gets them ready. The bumps on our own cars were upside down, which made them look worse than they are |
| [x] | The garbage bags look janky | About 1,000 homemade ones made way for Treyarch's, most of them in black, a colour they don't come in |
| [x] | The junkyard looks janky | Treyarch's burnt-out pickup and car replace every flattened car. The garbage mountain is rounder, and slides out onto the road instead of ending in a straight edge |
| [x] | More variety in the trash. How much of it there is is good | 111 more kinds of things, all from the Mod Tools' own library. Everything is where it was, and there's as much of it |
| [x] | Models mustn't slow the game down | All of the new ones have lighter versions for further away, and so do the bags, which never had any |
| [x] | Better lighting, so it looks more like a real map | In a version of its own, so I can see what it changes. It copies two of Treyarch's sunny maps, which come with the Mod Tools. They have 245 light probes each, and we had 11, all indoors. Now there are 92. Our lamps were about 50 times too weak, there was no contrast at all, and the sun left the fronts of the trailers in the shade. Our darkest colours came out almost black, because the game counts them differently |
| [ ] | Look at the light again after playing it | Is it too dark or too bright anywhere? Then build it once with Light on Medium instead of Low |

## Fourth playtest notes, 30 December

My notes from playing 0.7.

| | My note | What was wrong, and how it's fixed |
|---|---|---|
| [x] | Some things are still floating | 160 did, and 15 stacks of boards went right through walls and fences. All fixed, but not built yet. `tools/preview/floating.py` finds them, and names the line of code that made each one |
| [ ] | More assets in the game, to make it look unique | I pick from a list of things seen in the backgrounds of the show. Everything becomes our own design |
| [x] | A good lawnmower | Our own design, made with Higgsfield. It stands on the entrance road and behind the supervisor's office |
| [x] | An air conditioner on the ice rink, humming | A real one on the roof of the Ice Box, and a hum we made ourselves in `tools/sound.py` |
| [x] | Two really good cars outside Julian's | **The Duchess,** a worn-out car that somebody lives in. I picked black spray paint over sun-bleached orange with the front passenger door missing, from two sketches. Then I asked for something more like a Chrysler New Yorker. It's a long, boxy seventies four-door now, with a face of its own, because a real make isn't ours, and with that door missing it would be the car from the show. It has one light blue fender, a plaid bench seat and curtains. **A black coupe,** like a Monte Carlo but our own, with a hockey stick for a spoiler. Both were made with Higgsfield, for 49.75 and 44.5 credits. Their pictures and models are in `free-models/higgsfield/` |
| [x] | A red convertible, like the Corvette Cyrus drives, parked somewhere in the park | Our own low two-seater with the top down and gold wheels, on the entrance road. Made with Higgsfield, for 44.5 credits |
| [x] | A Cybertruck in a couple of places, one of them in the Dump | Our own take on it: a pickup that somebody in the park welded together from flat steel sheets, with a fridge door in it. One is in the Dump and one at the front gate. Made with Higgsfield, for 44.5 credits |
| [x] | Turntables, a microphone and speakers in J-Roc's trailer, for more personality | In `tools/studio.py`: a stage at one end, the turntables on his desk, a brake light that says RECORDING, gold records (12 sold), a mural and posters |
| [x] | The other nine from my list | Made with Higgsfield in my other session: a camper van at the front gate, three grills, a welding mask, a boom box on the Duchess, coolers, a pet carrier and a folding lawn chair |
| [x] | The wheels on Julian's car don't match. Make sure they do, on every car | Higgsfield mixed two kinds. `wheel=` in `tools/free_models.py` takes the best wheel of a car and puts a copy in all four places. Four of our older sedans had odd hubcaps on purpose, and don't anymore |
| [x] | A convenience store like Cory and Trevor's: basically a shed that sells cigarettes and bootleg DVDs | Against the lake end of their trailer, in `tools/store.py`. Our own shed, name and signs, with made-up cigarettes and movies |
| [x] | The machines in the laundromat face the wrong way | The ten washers did, in 0.7. In 0.8 they have their backs to the wall. The eight dryers were already right |
| [x] | The cats look fake. Make them look more real, with different kinds and realistic fur patterns | Twelve cats made with Higgsfield, each with its own body and coat, for 65 credits. `tools/fur.py` draws the hairs, because Higgsfield doesn't. Same spots as before. Waits for its first test in the game |
| [x] | A very detailed shed for somebody who loves cats | Our own guest shed, Bed & Beans, rebuilt in `tools/shed.py`. It keeps its own name, shape and colours, and isn't a copy of anybody's |
| [x] | An area with a lot of barbecues, as a nod to the season 3 episode | A repair yard next to Randy's: grills for sale, parts, and a bench with sparks. Our own signs and layout |
| [x] | A wrecked corner, as a nod to the start of season 2 | On Trailer Row, right behind the first gate: the pickup, and a living room on the lawn with a small fire |
| [x] | The pickup on its roof is on fire | Treyarch's burnt pickup, `veh_t7_civ_truck_pickup_dead`, looks right upside down. The Mod Tools also have three fires made for vehicles: `fire/fx_fire_vehicle_sector`, `destruct/fx_vdest_car_fire_burn` (with smoke) and `destruct/fx_vdest_car_engine_fire_frnt` (with sparks). Any new effect needs a line in the zone file |
| [x] | A couple of toilets on the front yard | Two real toilets are in the Mod Tools. They go on the grass by the start trailer, where everybody sees them first |
| [x] | With a gate not bought, you can sit in the alley in front of it and have every zombie come from the front. Bring them through the gates at the back, or in the corners. It should feel like a real zombies map | I found it at Catnap Acres. The stock game picks a random spot for every zombie, so 22 of the 23 ways in came up that alley from one side. Now they dig in under every shut gate, there are 25 more spots in corners, and `dea_campers.gsc` sends more than half of them up behind anybody who sits still. Places outside where one view covers nearly all of them went from 3,487 to 415, out of 8,272. `tools/test/camping.py` counts them |
| [x] | No camping in Julian's trailer either, but not through the windows. The other trailers stay as they are | Two holes in the floor, for 0.8.1. When somebody sits still indoors, the script now picks spots on the same floor first, because zombies from outside still have to walk in through the front door. Good spots to camp in there went from all 47 to 4 |

**Done so far, all without Higgsfield:** 2, 6, 8 to 12, 14, 15, 17 to 19, 21 to 28 and most of 20, for version 0.8. The rest wait for models. I'm connecting Higgsfield to Claude, to make the models that nobody has. That has a session of its own.

What I can pick from, seen in set photos and stills. "Ready" means the Mod Tools have a real model:

- **Vehicles:** 1 ride-on lawnmower, 2 burning pickup on its roof (ready), 3 sedan somebody lives in, 4 camper van and a bus as a home, 5 police car (ready)
- **Yards:** 6 couch and armchair on the grass (ready), 7 cable-spool table (on the map), 8 tire swing, 9 pallet fence with a rug (ready), 10 white picket fence, 11 porch with lattice, 12 hanging flower baskets, 13 folding lawn chairs and a lounger, 14 picnic table with a cooler, 15 toolbox on a post as a mailbox, 16 boom box, 17 overflowing garbage cans (ready)
- **Barbecue yard:** 18 grills in every state (one is ready), 19 loose lids, legs and burners, 20 welding corner (gas bottles are ready), 21 propane tanks (on the map)
- **Cat lover's shed:** 22 outside: patched walls, sagging roof, barn lamp, 23 around it: shopping carts, broken appliances, coolers, pet carriers, fishing rods, 24 inside: bunk bed, knitted blanket, crammed shelves
- **Wrecked corner:** 25 split garbage bags and paper (on the map), 26 tipped-over shelves and smashed chairs (ready), 27 small fires
- **Indoors:** 28 bare walls with insulation, crooked lamps, extension cords

## Movies and novels, 31 December

My ideas while we talked about the store. **All of it is built and has passed its checks, and waits for its first test in the game.** It was also a test of a new way of working: Higgsfield makes a picture, and it ends up on something in the game.

| | My note | What was done |
|---|---|---|
| [x] | Funny, raunchy AI covers for the 18 bootleg movies, made with my Higgsfield | 12 kept the titles they had, and the six that only had marker on them became new movies. Crude jokes, but nothing naked. 9 credits |
| [x] | Scatter the movies around the trailers too, in a case of our own that costs nothing | Our own case in `tools/models.py`: one for each movie, a back cover, an open one with its disc, and three piles. `tools/library.py` says where they lie |
| [x] | About 20 thick novels: corny romances with a windswept man on the cover, and a parody of the Hunger Games | Ten romances by Desiree Thunderbutt, two books of The Hangry Trials, and eight other parodies. Paperbacks with a curled corner, hardcovers with a round spine, piles and rows. The man is invented. 10 credits |
| [x] | No movies and books on the ground. Put them on coffee tables, in front of the couch or the TV | Eight low tables of our own, one at every couch and one at the TV in Julian's addition. They're narrow, so there's still 96 or more to run past. What lay in the office, the laundromat and High Rent went on the filing cabinets, a blanket and the good chair. Made and checked, but not built yet |
| [x] | A hidden quest: all 20 novels in random places every game, and whoever finds them can buy the Ray Gun. No clues about which are left. They glow green, and picking one up shows a count and nothing more. Only the novels, and you have to be able to tell them from the movies | `dea_novels.gsc`. 87 hiding places, and each game uses 20, with at least one in every area. After the last one, Marguerite's bookcase slides aside, and the Ray Gun behind it costs 5,000. The single novels for show are gone, so one lying by itself is always part of it. Made and checked, but not built yet |
| [x] | A TV that's on, with MP4s I made | All five clips from `Videos/higgers`, one after another, on the old set in Julian's addition, with their own sound. The game plays one video at a time, so every TV would show the same. Made and checked, but not built yet, and I've never seen it work in the game |

## Small changes, 31 December

| | My note | What was done |
|---|---|---|
| [x] | Not two Pack-a-Punches at the same time. One that moves to another place every round, as in Call of the Dead, with a third place in the opposite corner of the map | `dea_pack.gsc`. It starts in Julian's, then goes to one of the other two at random. The third place is in the campground, beside the camp kitchen, as far from the still as the park goes. Made and checked, but not built yet |

## Later phases

Agree the details of each one with me when we get there.

- Phase 6: the rest of the park, with power, perks, wall buys and the mystery box. **Built on 28 December, waiting for its first test in the game.** After the first test I asked for a bigger, more ambitious park, no zombies through the start trailer's windows, a Pack-a-Punch in there, and the power at least three doors away.
- Phase 7: Lahey's Still, Pack-a-Punch and one simple quest.
- Phase 8: full detail pass on junk, grass, trailer interiors, lighting and sound. **Started early, on 28 December:** textures, roofs, woods, junk and furniture are in. After my second test I asked for real-looking old cars, water that splashes, windows you can shoot out of, a lot more detail, and a bar and gym, a guest shed, a burger RV and a mattress ring. Those are built as our own designs and are waiting for their first test. Still to do: sound, lighting and more inside the trailers.
- Phase 9: online co-op test. Publish the map to the Steam Workshop, where it [starts out hidden](https://steamcommunity.com/sharedfiles/filedetails/?id=3737598953). Change its visibility to Unlisted, because a hidden map can only be seen by me, and send my friend the link. We both subscribe to it, one of us hosts a private game, and the other joins.
