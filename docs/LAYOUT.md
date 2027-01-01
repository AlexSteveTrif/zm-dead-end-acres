# Layout

The whole park, laid out like a classic Call of Duty zombies map.

![Map of Sunnyvale](sunnyvale-map.svg)

The 3D version, `docs/sunnyvale-3d.html`, shows the plan as it was on 27 December. The real map has moved on: this page is the current one.

## How to read it

- **Units:** 1 unit = 1 inch in Radiant, the level editor. A player is 72 tall and 32 wide.
- **Scale:** the game's world is built about 20% bigger than real life, because true sizes feel cramped. Trailers are 192 x 768, or 16 x 64 ft in the game.
- **Positions:** X runs west to east, Y runs south to north. X 0, Y 0 is on the lane in front of Julian's trailer.
- **Zone:** an area the game switches on when players can reach it. Zombies only spawn in zones that are on.
- **Ground spawn:** a zombie climbs out of the ground. In the story, these are the patches where the grass is too tall and too green.
- **Hole:** a zombie digs its way in under a gate that's still shut. There's one on both sides of every gate, and they close when it's bought.
- **Floor spawn:** a zombie comes up through a hole in a trailer's floor. Only Julian's has them.
- **Window spawn:** a zombie tears the boards off a window and climbs out of a trailer you can't enter. Players can rebuild the boards for points. There are none in the trailers you can go into.

## Based on the real park

This follows the season 3 Sunnyvale in our aerial photo: one road in, a T-junction, a lane with trailers end-on to it on both sides, a lake down one side and a turnaround at the far end. The real lane is about twice as long. Ours is shortened so nothing is a long, empty run. Catnap Acres is where the woods are in the photo.

## Built for training zombies

Training means running in a circle so every zombie ends up behind you in one line. For that you need room, something to run around, and a way out. So:

- Every area has at least two ways out once its doors are open.
- Every area has something solid to run round, from a parked car to a mountain of garbage. Nowhere is more than 170 units from a wall, a car or a pile of junk.
- Most areas have a small loop for early rounds and a bigger one for later.
- Six long laps link the areas together, so you can keep moving through the whole map.

A test bot runs every loop for 90 seconds with 24 zombies after it. It never steers round anyone, so it gets hit far more than a person would. What counts is how the loops compare, in hits over the last 55 seconds:

| | Loops |
|---|---|
| Best for training, 0 to 14 hits | Round the campground, around the mattress ring, through Tyrone's, through Phil's, round the obstacle course, round the still, around Barb's flower bed |
| Good, 15 to 25 | Through Suds and Snacks, through J-Roc's, around the garbage mountain, through the Ice Box, around the pile-up, around the guest shed, around the burger RV |
| Tight, 29 to 43 | Mrs. Peterson's, the sleeper, High Rent, the pump house, the boats, the motorhome, the parked cars, the giant can |
| Early rounds only, 52 to 57 | The bar deck, and around Zoomies through the ring of fire |

For comparison, the same bot took 57 hits running round Ricky's car on the first version of the map.

<!-- loops:start -->
| Loop | Where | Length | Narrowest spot |
|---|---|---|---|
| 1 | Around the parked cars. Julian's | 1150 units, about 29 m | 96 |
| 19 | Around the pile-up. Julian's | 1280 units, about 33 m | 128 |
| 2 | Over the bar deck and round the lot. Julian's | 1280 units, about 33 m | 96 |
| 3 | Around Phil's, and through it. Trailer Row | 1930 units, about 49 m | 96 |
| 20 | Around Tyrone's, and through it. Trailer Row | 1940 units, about 49 m | 96 |
| 4 | Around Mrs. Peterson's. Trailer Row | 2450 units, about 62 m | 136 |
| 5 | Around J-Roc's, and through it. Trailer Row | 2010 units, about 51 m | 96 |
| 6 | Around the giant can. Catnap Acres | 1250 units, about 32 m | 112 |
| 21 | Around Zoomies, and through the ring of fire. Catnap Acres | 1010 units, about 26 m | 104 |
| 7 | Around the guest shed. Catnap Acres | 1380 units, about 35 m | 112 |
| 8 | Around the burger RV. Front Gate | 1840 units, about 47 m | 128 |
| 9 | Around Barb's flower bed. Supervisor's Office | 1800 units, about 46 m | 96 |
| 16 | Around the mattress ring. Supervisor's Office | 1730 units, about 44 m | 128 |
| 10 | Around the boats. The Docks | 1300 units, about 33 m | 136 |
| 11 | Around the garbage mountain. The Dump | 2570 units, about 65 m | 144 |
| 12 | Around the sleeper. The Dump | 1420 units, about 36 m | 128 |
| 22 | Up through High Rent. The Dump | 2070 units, about 53 m | 96 |
| 23 | Around the Ice Box, and through it. Low Rent Lane | 2230 units, about 57 m | 96 |
| 24 | Around Suds and Snacks, and through it. Low Rent Lane | 2140 units, about 54 m | 96 |
| 14 | Around the pump house. Lahey's Still | 1390 units, about 35 m | 112 |
| 15 | Around the motorhome. The Campground | 1270 units, about 32 m | 136 |
| N | North lap. Julian's, Front Gate, Supervisor's Office | 4000 units, about 102 m | 128 |
| W | West lap. Julian's, Trailer Row, Catnap Acres, Front Gate | 5310 units, about 135 m | 112 |
| E | Lake lap. Julian's, Supervisor's Office, The Docks, Trailer Row | 6240 units, about 158 m | 96 |
| S | South lap. Trailer Row, The Dump, Low Rent Lane, Catnap Acres | 7430 units, about 189 m | 96 |
| C | Campground lap. Julian's, Supervisor's Office, The Campground, Front Gate | 6170 units, about 157 m | 96 |
| 28 | Round the obstacle course. Catnap Acres | 2470 units, about 63 m | 112 |
| 29 | Round the campground. The Campground | 2360 units, about 60 m | 144 |
| 30 | Round the still. Lahey's Still | 1830 units, about 46 m | 112 |
| P | Power lap. Trailer Row, The Dump, Lahey's Still | 3980 units, about 101 m | 112 |
| 13 | Through J-Roc's studio (a shortcut, not a loop). Trailer Row | 1030 units, about 26 m | 96 |
| 17 | Through the guest shed (a shortcut, not a loop). Catnap Acres | 620 units, about 16 m | 112 |
| 18 | Over the mattress ring (a shortcut, not a loop). Supervisor's Office | 580 units, about 15 m | 96 |
| 25 | Through the office (a shortcut, not a loop). Supervisor's Office | 700 units, about 18 m | 96 |
| 26 | Through Marguerite's (a shortcut, not a loop). The Docks | 800 units, about 20 m | 96 |
| 27 | Through the Back Forty (a shortcut, not a loop). The Dump | 400 units, about 10 m | 128 |
<!-- loops:end -->

The game's own guideline is at least 160 wide for a lane you fight in, with short pinch points down to 96.

## The areas

**Julian's (`start_zone`).** Players start in the driveway, facing a long raised deck with a bar and a small gym on it. A black coupe is parked beside Ricky's car, and there's a bathtub kart on the lawn. On the lane, a bread van and a yellow hatchback have run into each other. Steps at each end of the deck make it part of a loop. You can look and shoot out of the trailer through five windows, and no zombies come in through them. The Pack-a-Punch is inside when the game starts, and works once the power is on. Three doors lead out, all the same price, so the first choice is yours.

**Trailer Row (`row_zone`).** The long lane by the lake. Half a house is stuck across it, so you have to go around or through a trailer. J-Roc's, Tyrone's and Phil's all have a door at each end. The gaps between the lake-side trailers join the lane to the shore path.

**Front Gate (`gate_zone`).** The entrance, with the park sign and Mr. Lahey's car stuck in the gate. A burger RV and its tables sit in the middle of the lot, with a grease fire you can set off behind it.

**Catnap Acres (`field_zone`).** A cat daycare with its own obstacle course, in what used to be Bubbles' Field. You run it the way the cats do: down a tunnel that is a cat's mouth, through four hoops and over poles at shin height. The hoops and poles stop nobody. Only the stands that hold them up are solid. Five sheds are cat rooms, and the sixth, the guest shed, has a doorway at each end and Stamin-Up inside. A giant can of cat food, a sandbox and a pair of ramps stand in the middle to run round.

**Supervisor's Office (`office_zone`).** Mr. Lahey's trailer has a door at each end, a mystery box spot and Mule Kick. Lucy and Sarah's salon is across the yard. A fallen spruce blocks the lane, so the way through is past the office or through it. At the end are Barb's flower bed and the mattress ring, where you can pay for a time-out.

**The Docks (`docks_zone`).** The quiet end of the shore, with nets, boats and a bait stand. You can run through Marguerite's, where Speed Cola is. The dock has only one way off.

**Low Rent Lane (`lane_zone`).** The west half of the old Dump. Two trailers here are open: the Ice Box, which has a hockey rink in it and Juggernog at one end, and Suds and Snacks, a laundromat with snack machines and a lint trap that catches fire. The whole rink is slippery, apart from the black mats at the doors. The trailer marked for rent isn't empty. Randy, who turns the power on, is behind the locked door.

**The Dump (`dump_zone`).** A garbage mountain taller than the trailers, with one path round it. High Rent, a trailer up on crushed cars, has stairs at both ends and a mystery box spot inside. At the east end are a truck's sleeper cab that somebody lives in, and the Back Forty, a hangout with a bar made of doors.

**The Campground (`camp_zone`).** A clearing in the woods between the gate and the end of the lane, with an old motorhome to run around. The Loo-nar Lander takes off from here. One of the three places for the Pack-a-Punch is by the north fence, beside the camp kitchen.

**Lahey's Still (`still_zone`).** A walled yard behind the Dump with another place for the Pack-a-Punch, and the lander's other pad. The breaker box that used to be on the pump house is gone, and a sign says where. Door 14 joins it to the lake path, and opens from both sides.

## Doors

<!-- doors:start -->
| Door | Joins | Cost |
|---|---|---|
| 1 | Julian's and Trailer Row | 750 points |
| 2 | Julian's and Supervisor's Office | 750 points |
| 3 | Julian's and Front Gate | 750 points |
| 4 | Front Gate and Catnap Acres | 1000 points |
| 5 | Trailer Row and Catnap Acres | 1000 points |
| 6 | Trailer Row and The Dump | 1000 points |
| 7 | Catnap Acres and Low Rent Lane | 1000 points |
| 8 | Supervisor's Office and The Docks | 1000 points |
| 9 | The Docks and Trailer Row | 1000 points |
| 10 | Front Gate and Supervisor's Office | 1000 points |
| 11 | The Dump and Lahey's Still | 1250 points |
| 12 | Front Gate and The Campground | 1000 points |
| 13 | The Campground and Supervisor's Office | 1000 points |
| 14 | Trailer Row and Lahey's Still | 750 points |
| 15 | Low Rent Lane and The Dump | 1000 points |
<!-- doors:end -->

The prices are a starting point. Players should start with 500 points, so a 750 door takes a few kills. We'll adjust them after you've played it.

## Text map

Each square is 128 x 128 units. The numbers are the south edge (Y) and west edge (X) of the squares.

<!-- map:start -->
```text
  2560 |                                                                ~~~~~~~~~~~~
  2432 |  ..................................................            ~~~~~~~~~~~~
  2304 |  ..................................................            ~~~~~~~~~~~~
  2176 |  ..................13..............oooooooo........            ~~~~~~~~~~~~
  2048 |  ..............%%..................oooooooo........            ~~~~~~~~~~~~
  1920 |  ..................................................            ~~~~~~~~~~~~
  1792 |  ..................................................    ............~~~~~~~~
  1664 |  ..................................XXXXXXXX############............~~~~~~~~
  1536 |  ..................    LLLLLLLLLLLLXXXXXXXX############............~~~~~~~~
  1408 |  ......1212............LLLLLLLLLLLL........D8..............................
  1280 |  ..................10......................D8..............................
  1152 |  ....BBBBBBBB..............................############............~~~~~~~~
  1024 |  ....BBBBBBBB......    SSSSSSSSSSSS........############............~~~~~~~~
   896 |  ..................    SSSSSSSSSSSS........      ..................~~~~~~~~
   768 |  ..%%..................................D2D2      ..................~~~~~~~~
   640 |  ..................D3......................############............~~~~~~~~
   512 |  ..................D3................CCCC..############........~~~~~~~~~~~~
   384 |####..####..####D4D4..............................      ........~~~~~~~~~~~~
   256 |####  ####  ####....JJJJJJJJJJJJJJJJ..............      ..D9....~~~~~~~~~~~~
   128 |####  ####  ####....JJJJJJJJJJJJJJJJ....%%..############........~~~~~~~~~~~~
     0 |####  ####  ####....JJJJ....................############........~~~~~~~~~~~~
  -128 |####  ####  ####....JJJJ..........P*......CC      ..............~~~~~~~~~~~~
  -256 |####  ####  ####............CCCC..........CC      ..............~~~~~~~~~~~~
  -384 |####..####..####............CCCC............############........~~~~~~~~~~~~
  -512 |  ..................    ############D1D1....############........~~~~~~~~~~~~
  -640 |  ..................    ############............................~~~~~~~~~~~~
  -768 |  ..............................................................~~~~~~~~~~~~
  -896 |  ................D5........................############........~~~~~~~~~~~~
 -1024 |  ......................RRRRRRRRRRRRXXXXXXXX############........~~~~~~~~~~~~
 -1152 |  ......................RRRRRRRRRRRR............................~~~~~~~~~~~~
 -1280 |  ......BBBB............................%%......................~~~~~~~~~~~~
 -1408 |  ..........................................############........~~~~~~~~~~~~
 -1536 |  ......................############........############........~~~~~~~~~~~~
 -1664 |  ..................    ############............................~~~~~~~~~~~~
 -1792 |  ..................                ............................~~~~~~~~~~~~
 -1920 |        ....D7..................oooo....D6D6............  1414
 -2048 |        ................................................  ....
 -2176 |        ..############..######oo..........................................
 -2304 |        ..############..######oo..oooooooooooo............................
 -2432 |        ....................15....oooooooooooo....oo....11................
 -2560 |        ####################......oooooooooooo..........11................
 -2688 |        ####################..............................................
 -2816 |        ......................oo......######..............................
 -2944 |        ......................oo......      ..............................
     Y +|-------|-------|-------|-------|-------|-------|-------|-------|-------|
     X  -2560   -2048   -1536   -1024   -512    0       512     1024    1536    2048
```
<!-- map:end -->

| Mark | Meaning | Mark | Meaning |
|---|---|---|---|
| `..` | Open ground | `D1` to `15` | Doors |
| `JJ` | Julian's trailer | `CC` | Ricky's car and Lahey's car |
| `RR` | J-Roc's | `BB` | The burger RV and the giant can of cat food |
| `LL` | Lahey and Randy's | `oo` | Junk to run around |
| `SS` | Lucy and Sarah's salon | `##` | The other trailers |
| `XX` | A blocked road | `%%` | Something small to run around |
| `P*` | Player start | `~~` | Lake |

Blank squares are off the map: trees, fences and back yards.

## Zombie spawns

<!-- spawns:start -->
| Spawn | Area | Type | Where | X, Y |
|---|---|---|---|---|
| W1 | Julian's | Window | Out of Jacob's, into the back of Julian's lot | -800, -528 |
| W2 | Julian's | Window | Out of the burned trailer, onto the lane | 336, 160 |
| W3 | Julian's | Window | Out of Cory and Trevor's, into the yard across the lane | 352, 656 |
| A3 | Julian's | Ground | West end of Julian's lawn | -1144, -312 |
| A4 | Julian's | Ground | Yard across the lane | 384, 384 |
| A5 | Julian's | Ground | Entrance road, by Door 3 | -1072, 720 |
| A6 | Julian's | Ground | In front of Cory and Trevor's | 176, 736 |
| A7 | Julian's | Ground | Corner of the lawn, by the addition | -1184, -128 |
| A8 | Julian's | Ground | Halfway down the entrance road | -616, 784 |
| A9 | Julian's | Floor | Up through the floor of Julian's, by the bed | -424, 184 |
| A10 | Julian's | Floor | Up through the floor of Julian's addition | -1152, 104 |
| T1b | Julian's | Hole | Under gate 1, while it's shut | -128, -360 |
| T2a | Julian's | Hole | Under gate 2, while it's shut | 128, 808 |
| T3b | Julian's | Hole | Under gate 3, while it's shut | -1192, 640 |
| W4 | Trailer Row | Window | Out of the back of Jacob's | -640, -560 |
| W5 | Trailer Row | Window | Out of Donny's, behind J-Roc's | -800, -1552 |
| W7 | Trailer Row | Window | Out of Mrs. Peterson's | 768, -1360 |
| B1 | Trailer Row | Ground | South end of the lane | -176, -1720 |
| B2 | Trailer Row | Ground | Beside Tyrone's | 944, -544 |
| B3 | Trailer Row | Ground | North end of the lake path | 1392, 144 |
| B4 | Trailer Row | Ground | South end of the lake path | 1328, -1696 |
| B5 | Trailer Row | Ground | Behind J-Roc's | -1192, -1392 |
| B6 | Trailer Row | Ground | Yard behind Tyrone's | 896, -64 |
| B7 | Trailer Row | Ground | Beside J-Roc's | -528, -760 |
| B8 | Trailer Row | Ground | Behind the half house | 176, -1160 |
| B9 | Trailer Row | Ground | Behind Phil Collins' | 912, -1120 |
| B10 | Trailer Row | Ground | Water's edge, on the lake path | 1400, -800 |
| B11 | Trailer Row | Ground | Between Tyrone's and Phil Collins' | 352, -600 |
| B12 | Trailer Row | Ground | West end of the yard behind Tyrone's | 672, -40 |
| B13 | Trailer Row | Ground | Behind Mrs. Peterson's | 712, -1528 |
| T1a | Trailer Row | Hole | Under gate 1, while it's shut | -128, -472 |
| T5b | Trailer Row | Hole | Under gate 5, while it's shut | -1256, -800 |
| T6b | Trailer Row | Hole | Under gate 6, while it's shut | 128, -1768 |
| T9a | Trailer Row | Hole | Under gate 9, while it's shut | 1200, 232 |
| T14b | Trailer Row | Hole | Under gate 14, while it's shut | 1312, -1768 |
| W9 | Front Gate | Window | Out of the rental trailer | -2016, 368 |
| C1 | Front Gate | Ground | Beside the Sunnyvale sign | -2320, 912 |
| C2 | Front Gate | Ground | East side of the lot | -1440, 832 |
| C3 | Front Gate | Ground | West side of the lot | -2240, 1400 |
| C4 | Front Gate | Ground | Behind the burger RV | -1472, 1280 |
| C5 | Front Gate | Ground | South side of the entrance road | -1824, 512 |
| C6 | Front Gate | Ground | South-west corner, in front of the other rental | -2368, 488 |
| T3a | Front Gate | Hole | Under gate 3, while it's shut | -1304, 640 |
| T4b | Front Gate | Hole | Under gate 4, while it's shut | -1408, 472 |
| T10a | Front Gate | Hole | Under gate 10, while it's shut | -1304, 1312 |
| T12a | Front Gate | Hole | Under gate 12, while it's shut | -1920, 1448 |
| W10 | Catnap Acres | Window | Out of the back end of Sam Losco's | -1632, -240 |
| W11 | Catnap Acres | Window | Out of the side of Sam Losco's, onto the path | -1616, 64 |
| D1 | Catnap Acres | Ground | North-west corner | -2336, -416 |
| D2 | Catnap Acres | Ground | South-east corner | -1440, -1664 |
| D3 | Catnap Acres | Ground | South-west corner | -2320, -1696 |
| D4 | Catnap Acres | Ground | North-east corner | -1424, -480 |
| D5 | Catnap Acres | Ground | Behind the guest shed | -1840, -448 |
| D6 | Catnap Acres | Ground | By the tractor | -2256, -1040 |
| D7 | Catnap Acres | Ground | On the path | -1408, 240 |
| D8 | Catnap Acres | Ground | Behind Spa Day | -1408, -1232 |
| D9 | Catnap Acres | Ground | Nook in the west fence | -2376, -1240 |
| T4a | Catnap Acres | Hole | Under gate 4, while it's shut | -1408, 360 |
| T5a | Catnap Acres | Hole | Under gate 5, while it's shut | -1368, -800 |
| T7b | Catnap Acres | Hole | Under gate 7, while it's shut | -1744, -1768 |
| E1 | Supervisor's Office | Ground | Behind the office | -1120, 1760 |
| E2 | Supervisor's Office | Ground | Behind the mattress ring | -768, 2384 |
| E3 | Supervisor's Office | Ground | North-east corner | 672, 2368 |
| E4 | Supervisor's Office | Ground | Beside Barb's | 672, 1968 |
| E5 | Supervisor's Office | Ground | Yard, west end | -1136, 1216 |
| E6 | Supervisor's Office | Ground | South end of the lane | 176, 992 |
| E7 | Supervisor's Office | Ground | Behind the fallen spruce | 0, 1792 |
| E8 | Supervisor's Office | Ground | In front of the fallen spruce | -192, 1520 |
| E9 | Supervisor's Office | Ground | Corner behind the mattress ring | -1136, 2464 |
| E10 | Supervisor's Office | Ground | Back fence, behind Barb's flower bed | 400, 2520 |
| E11 | Supervisor's Office | Ground | Back fence, behind the mattress ring | -680, 2528 |
| E12 | Supervisor's Office | Ground | Far corner, behind Barb's | 728, 2520 |
| T2b | Supervisor's Office | Hole | Under gate 2, while it's shut | 128, 920 |
| T8a | Supervisor's Office | Hole | Under gate 8, while it's shut | 232, 1424 |
| T10b | Supervisor's Office | Hole | Under gate 10, while it's shut | -1192, 1312 |
| T13b | Supervisor's Office | Hole | Under gate 13, while it's shut | -1192, 2224 |
| W13 | The Docks | Window | Out of Barb's | 640, 1680 |
| F1 | The Docks | Ground | South end of the shore | 1440, 416 |
| F2 | The Docks | Ground | Yard behind Marguerite's | 928, 832 |
| F3 | The Docks | Ground | North end of the shore | 1120, 1760 |
| F4 | The Docks | Ground | Water's edge | 1648, 1712 |
| F5 | The Docks | Ground | Between Barb's and Marguerite's | 960, 1440 |
| F6 | The Docks | Ground | The point | 1648, 832 |
| F7 | The Docks | Ground | End of the dock | 2136, 1400 |
| T8b | The Docks | Hole | Under gate 8, while it's shut | 344, 1424 |
| T9b | The Docks | Hole | Under gate 9, while it's shut | 1200, 344 |
| W15 | Low Rent Lane | Window | Out of the trailer for rent, into the middle of the lane | -1968, -2576 |
| W16 | Low Rent Lane | Window | Out of the trailer for rent, onto the back lane | -1808, -2608 |
| L1 | Low Rent Lane | Ground | North-west corner | -1984, -1968 |
| L2 | Low Rent Lane | Ground | North-east corner | -768, -1936 |
| L3 | Low Rent Lane | Ground | Between the trailers | -1664, -2592 |
| L4 | Low Rent Lane | Ground | Between the Ice Box and Randy's | -1088, -2176 |
| L5 | Low Rent Lane | Ground | South-east corner | -768, -2832 |
| L6 | Low Rent Lane | Ground | West end of the back fence | -1960, -2848 |
| L7 | Low Rent Lane | Ground | Back fence, behind Suds and Snacks | -1504, -2848 |
| L8 | Low Rent Lane | Ground | Corner in front of Randy's | -744, -2056 |
| L9 | Low Rent Lane | Ground | North fence, in front of the Ice Box | -1960, -1904 |
| T7a | Low Rent Lane | Hole | Under gate 7, while it's shut | -1744, -1880 |
| T15a | Low Rent Lane | Hole | Under gate 15, while it's shut | -728, -2384 |
| G1 | The Dump | Ground | West side, by the gate to the lane | -416, -2432 |
| G2 | The Dump | Ground | Below High Rent | -96, -2584 |
| G3 | The Dump | Ground | North-east corner | 928, -2080 |
| G4 | The Dump | Ground | Behind the sleeper | 944, -2272 |
| G5 | The Dump | Ground | South-east side of the mountain | 480, -2560 |
| G6 | The Dump | Ground | North-west side of the mountain | -384, -2064 |
| G7 | The Dump | Ground | Inside the Back Forty | 704, -2688 |
| G8 | The Dump | Ground | Below the semi-trailer | 464, -2096 |
| G9 | The Dump | Ground | Corner west of High Rent | -512, -2784 |
| G10 | The Dump | Ground | Corner behind the Back Forty | 952, -2776 |
| G11 | The Dump | Ground | North-west corner | -608, -1912 |
| G12 | The Dump | Ground | Beside High Rent, on the east side | 288, -2688 |
| T6a | The Dump | Hole | Under gate 6, while it's shut | 128, -1880 |
| T11a | The Dump | Hole | Under gate 11, while it's shut | 1000, -2464 |
| T15b | The Dump | Hole | Under gate 15, while it's shut | -616, -2384 |
| S1 | Lahey's Still | Ground | Beside the landing pad | 1376, -2656 |
| S2 | Lahey's Still | Ground | South-east corner | 1920, -2720 |
| S3 | Lahey's Still | Ground | North side | 1600, -2144 |
| S4 | Lahey's Still | Ground | Behind the pump house | 1760, -2704 |
| S5 | Lahey's Still | Ground | West side, by the crates | 1176, -2352 |
| S6 | Lahey's Still | Ground | North-east corner | 2080, -2144 |
| S7 | Lahey's Still | Ground | Behind the landing pad | 1160, -2808 |
| S8 | Lahey's Still | Ground | South fence, behind the pump house | 2048, -2808 |
| T11b | Lahey's Still | Hole | Under gate 11, while it's shut | 1112, -2464 |
| T14a | Lahey's Still | Hole | Under gate 14, while it's shut | 1312, -1880 |
| H1 | The Campground | Ground | West side, by the trees | -2352, 2144 |
| H2 | The Campground | Ground | East side | -1360, 1936 |
| H3 | The Campground | Ground | South-west corner | -2352, 1616 |
| H4 | The Campground | Ground | South-east corner | -1320, 1568 |
| H5 | The Campground | Ground | North side | -1840, 2448 |
| H6 | The Campground | Ground | North-west corner | -2360, 2528 |
| H7 | The Campground | Ground | North-east corner | -1320, 2520 |
| T12b | The Campground | Hole | Under gate 12, while it's shut | -1920, 1560 |
| T13a | The Campground | Hole | Under gate 13, while it's shut | -1304, 2224 |
<!-- spawns:end -->

## Perks, power and the box

<!-- items:start -->
| What | Area | X, Y |
|---|---|---|
| Quick Revive | Julian's | -600, 108 |
| Mystery box, later | Trailer Row | 984, -80 |
| Double Tap | Trailer Row | 984, -864 |
| Stamin-Up | Catnap Acres | -2160, -704 |
| Mystery box, can start here | Catnap Acres | -1376, -1520 |
| Mystery box, later | Supervisor's Office | -1000, 1568 |
| Mule Kick | Supervisor's Office | -440, 1632 |
| Speed Cola | The Docks | 288, 1184 |
| Mystery box, can start here | The Docks | 2208, 1408 |
| Juggernog | Low Rent Lane | -1184, -2176 |
| Mystery box, can start here | Low Rent Lane | -2032, -2784 |
| Mystery box, can start here | The Dump | 32, -2840 |
| Pack-a-Punch | Julian's | -388, 286 |
| Second Pack-a-Punch | Lahey's Still | 2064, -2464 |
| Third Pack-a-Punch | The Campground | -2136, 2536 |
| Deadshot | The Campground | -2408, 2048 |
| Mystery box, can start here | The Campground | -1600, 2536 |
<!-- items:end -->

Five of the seven perks are inside a trailer or a shed. Quick Revive is on the bar deck and Deadshot is at the campground.

**The mystery box starts somewhere else every game.** It's always two or three doors from the start: Catnap Acres, the Docks, the Dump, the Campground or Low Rent Lane, picked at random. Trailer Row and the office are only one door away, so it can't start there, but it can move to them later. It's never in Julian's.

**The Pack-a-Punch moves every round.** It can be in three places: in Julian's, in the campground and at Lahey's still, which are in opposite corners of the park. It's in Julian's for the first round. When a new round begins, it goes up in smoke and turns up in one of the other two, picked at random. It also moves while the power is still out, and it waits if somebody's gun is in it. `dea_pack.gsc` does this. The table of machines lists all three places.

**Randy turns the power on.** It's off when the game starts, and there is no switch. Four different cheeseburgers are out from the first round, each in another area. Take them to Randy's door on Low Rent Lane, together or one at a time, and he turns the power on: perks, the Pack-a-Punch, the traps and the lander. You never need more than five doors to find all four and reach him. `tools/layout.py` works out which sets of areas allow that, and every game uses one of them. These are all the hiding places:

<!-- burgers:start -->
| Area | Where |
|---|---|
| Julian's | On the weight bench |
| Julian's | On a yard sale table |
| Trailer Row | On the counter in Tyrone's |
| Trailer Row | On the floor of the half house, by the edge |
| Front Gate | On a picnic table by the burger RV |
| Front Gate | On the smoker's table |
| Catnap Acres | On the counter in the Snack Bar |
| Catnap Acres | On the check-in desk |
| Supervisor's Office | On the desk in the office |
| Supervisor's Office | On the bleachers |
| The Docks | On the fish table |
| The Docks | On the bait stand |
| The Dump | On the bar in the Back Forty |
| The Dump | On the sleeper's porch |
| Low Rent Lane | On top of a dryer |
| Low Rent Lane | On the laundromat floor, by the door |
| The Campground | On the log wall |
| The Campground | In the camp kitchen |
| Lahey's Still | On the bricks round the still |
| Lahey's Still | On the crates in the power yard |
<!-- burgers:end -->

## Traps, snacks and rides

Every trap costs 1,000 points and needs the power. Each one has a red switch at both ends.

<!-- traps:start -->
| Trap | Type | Works once this door is open |
|---|---|---|
| In the gate to Trailer Row | Electric | 1 |
| In the gate to the docks | Electric | 8 |
| In the middle of J-Roc's studio | Electric | 1 |
| In the gate from Low Rent Lane to the Dump | Electric | 15 |
| A grease fire behind the burger RV | Fire | 3 |
| The lint trap at Suds and Snacks | Fire | 7 |
<!-- traps:end -->

- **Snack machines** cost 500 points and give you something at random. There are two in Suds and Snacks and one each in Tyrone's, Marguerite's and the office.
- **The mattress ring** sells a time-out for 2,000 points. For 60 seconds nothing can hurt anyone standing in the ring, and the zombies crowd round outside. Then it needs two minutes before the next one.
- **The Loo-nar Lander** flies between the campground and the still. It costs 500 to ride, or 250 to call it over from the other pad, and it needs the power.
- **The rink** is slippery all over. The rubber mats at the doors aren't.

## Guns on the walls

Four assault rifles, three SMGs and a shotgun, spread over the first six areas you can reach. The Still, the Dump, Low Rent Lane and the Campground have none. The mystery box can give you others. Prices are the game's own.

<!-- guns:start -->
| Gun | Type | Cost | Area | Where |
|---|---|---|---|---|
| Sheiva | Assault rifle | 500 | Julian's | Across the lane, on the end of Cory and Trevor's |
| KRM-262 | Shotgun | 750 | Julian's | Front of Julian's |
| Kuda | SMG | 1250 | Trailer Row | On the end of Jacob's, just past Door 1 |
| KN-44 | Assault rifle | 1400 | Trailer Row | On the end of Mrs. Peterson's |
| Vesper | SMG | 1250 | Front Gate | On the end of Sam Losco's, by Door 4 |
| M8A7 | Assault rifle | 1500 | Catnap Acres | On the back end of the rental trailer |
| VMP | SMG | 1300 | Supervisor's Office | Front of the office |
| HVK-30 | Assault rifle | 1600 | The Docks | Back of Marguerite's |
<!-- guns:end -->

## Sizes

Trailer floors and Julian's deck are 48 above the ground. That's six steps, each 8 high and 16 deep. Rooms are 112 high inside, walls are 8 thick, and doorways are 96 wide and 96 high, so two zombies fit through at once. The top step is a landing, and there are at least 112 units of clear ground outside every window zombies climb out of.

<!-- sizes:start -->
| What | X from, to | Y from, to | Size | Height |
|---|---|---|---|---|
| Julian's | -1024, -256 | 128, 320 | 768 x 192 | 168 |
| Julian's addition | -1216, -1024 | -64, 320 | 192 x 384 | 168 |
| Jacob's | -1024, -256 | -640, -448 | 768 x 192 | 168 |
| J-Roc's | -1024, -256 | -1152, -960 | 768 x 192 | 168 |
| Donny's | -1024, -256 | -1664, -1472 | 768 x 192 | 168 |
| Lucy and Sarah's | -1024, -256 | 960, 1152 | 768 x 192 | 168 |
| Lahey and Randy's | -1024, -256 | 1472, 1664 | 768 x 192 | 168 |
| Barb's | 256, 1024 | 1600, 1792 | 768 x 192 | 168 |
| Marguerite's | 256, 1024 | 1088, 1280 | 768 x 192 | 168 |
| Cory and Trevor's | 256, 1024 | 576, 768 | 768 x 192 | 168 |
| Ray's old trailer | 256, 1024 | 64, 256 | 768 x 192 | 168 |
| Tyrone's | 256, 1024 | -448, -256 | 768 x 192 | 168 |
| Phil Collins' | 256, 1024 | -960, -768 | 768 x 192 | 168 |
| Mrs. Peterson's | 256, 1024 | -1472, -1280 | 768 x 192 | 168 |
| Sam Losco's | -1728, -1536 | -320, 448 | 192 x 768 | 168 |
| For rent | -2112, -1920 | -320, 448 | 192 x 768 | 168 |
| For rent too | -2496, -2304 | -320, 448 | 192 x 768 | 168 |
| The Ice Box | -1920, -1152 | -2272, -2080 | 768 x 192 | 168 |
| Randy's | -1024, -704 | -2272, -2080 | 320 x 192 | 168 |
| Suds and Snacks | -1600, -832 | -2688, -2496 | 768 x 192 | 168 |
| For rent, as is | -2048, -1728 | -2688, -2496 | 320 x 192 | 168 |
| High Rent | -160, 224 | -2864, -2672 | 384 x 192 | 168 |
| Julian's deck | -1024, -832 | -64, 128 | 192 x 192 | 48 |
| Bar deck | -832, -448 | -64, 128 | 384 x 192 | 48 |
| Guest shed floor | -2184, -1912 | -824, -616 | 272 x 208 | 16 |
| Mattress ring | -896, -640 | 2064, 2320 | 256 x 256 | 48 |
| Ice Box landing, north | -1856, -1760 | -2080, -1984 | 96 x 96 | 48 |
| Ice Box landing, south | -1312, -1216 | -2368, -2272 | 96 x 96 | 48 |
| Suds landing, north | -1008, -912 | -2496, -2400 | 96 x 96 | 48 |
| Suds landing, south | -1520, -1424 | -2784, -2688 | 96 x 96 | 48 |
| High Rent landing, west | -256, -160 | -2816, -2720 | 96 x 96 | 112 |
| High Rent landing, east | 224, 320 | -2816, -2720 | 96 x 96 | 112 |
| Bar steps | -448, -320 | -32, 64 | 128 x 96 | 48 |
| Julian's side steps | -960, -832 | -192, -64 | 128 x 128 | 48 |
| J-Roc's front steps | -448, -320 | -960, -832 | 128 x 128 | 48 |
| J-Roc's back steps | -960, -832 | -1280, -1152 | 128 x 128 | 48 |
| Salon steps, lane end | -448, -320 | 1152, 1280 | 128 x 128 | 48 |
| Salon steps, far end | -960, -832 | 1152, 1280 | 128 x 128 | 48 |
| Office front steps | -704, -576 | 1344, 1472 | 128 x 128 | 48 |
| Office back steps | -960, -832 | 1664, 1792 | 128 x 128 | 48 |
| Ring steps, lane side | -640, -544 | 2144, 2240 | 96 x 96 | 48 |
| Ring steps, far side | -992, -896 | 2144, 2240 | 96 x 96 | 48 |
| Tyrone's front steps | 320, 448 | -576, -448 | 128 x 128 | 48 |
| Tyrone's back steps | 704, 832 | -256, -128 | 128 x 128 | 48 |
| Phil's back steps | 784, 912 | -768, -640 | 128 x 128 | 48 |
| Phil's front steps | 336, 464 | -1088, -960 | 128 x 128 | 48 |
| Marguerite's front steps | 400, 528 | 1280, 1408 | 128 x 128 | 48 |
| Marguerite's back steps | 736, 864 | 960, 1088 | 128 x 128 | 48 |
| Ice Box steps, north | -1760, -1664 | -2080, -1984 | 96 x 96 | 48 |
| Ice Box steps, south | -1408, -1312 | -2368, -2272 | 96 x 96 | 48 |
| Suds steps, north | -1104, -1008 | -2496, -2400 | 96 x 96 | 48 |
| Suds steps, south | -1424, -1328 | -2784, -2688 | 96 x 96 | 48 |
| High Rent stairs, west | -480, -256 | -2816, -2720 | 224 x 96 | 112 |
| High Rent stairs, east | 320, 544 | -2816, -2720 | 224 x 96 | 112 |
| Ricky's car | -736, -512 | -352, -264 | 224 x 88 | 56 |
| Tyrone's car | 160, 256 | -256, -32 | 96 x 224 | 66 |
| Hockey net, west | -1016, -968 | 504, 600 | 48 x 96 | 48 |
| Hockey net, east | -464, -416 | 504, 600 | 48 x 96 | 48 |
| Picnic table, yard | 448, 576 | 512, 576 | 128 x 64 | 32 |
| Phil's taxi | -172, 52 | -1608, -1512 | 224 x 96 | 63 |
| Roc Pile van | -576, -368 | -1248, -1152 | 208 x 96 | 90 |
| Picnic table, row | 552, 680 | -640, -576 | 128 x 64 | 32 |
| Boat on a trailer | 632, 888 | -1056, -960 | 256 x 96 | 70 |
| Couch and fridge | 560, 752 | -1792, -1728 | 192 x 64 | 60 |
| Rowboat | 1376, 1472 | -1216, -992 | 96 x 224 | 30 |
| Picnic table, lake | 1344, 1472 | -704, -640 | 128 x 64 | 32 |
| Lumber pile | -896, -704 | -704, -640 | 192 x 64 | 40 |
| Old camper | -640, -416 | -1472, -1368 | 224 x 104 | 103 |
| Tires behind J-Roc's | -1280, -1216 | -1120, -992 | 64 x 128 | 40 |
| Lahey's car | -2432, -2208 | 600, 696 | 224 x 96 | 56 |
| Burger RV | -2112, -1664 | 1056, 1232 | 448 x 176 | 128 |
| Picnic table, burger left | -2048, -1920 | 960, 1024 | 128 x 64 | 32 |
| Picnic table, burger right | -1856, -1728 | 960, 1024 | 128 x 64 | 32 |
| Grease drums | -1664, -1568 | 1088, 1216 | 96 x 128 | 40 |
| Picnic table, gate east | -1376, -1280 | 1376, 1440 | 96 x 64 | 32 |
| Picnic table, gate west | -2432, -2304 | 1408, 1472 | 128 x 64 | 32 |
| Guest shed, west wall | -2192, -2184 | -832, -608 | 8 x 224 | 112 |
| Guest shed, east wall | -1912, -1904 | -832, -608 | 8 x 224 | 112 |
| Guest shed, front left | -2184, -2096 | -832, -824 | 88 x 8 | 112 |
| Guest shed, front right | -2000, -1912 | -832, -824 | 88 x 8 | 112 |
| Guest shed, back left | -2184, -2024 | -616, -608 | 160 x 8 | 112 |
| Guest shed, back right | -1928, -1912 | -616, -608 | 16 x 8 | 112 |
| Bunk bed | -2184, -2104 | -656, -616 | 80 x 40 | 76 |
| Shelves | -1936, -1912 | -800, -704 | 24 x 96 | 76 |
| Camp stove | -2184, -2144 | -808, -752 | 40 x 56 | 40 |
| Barb's flower bed | -224, 224 | 2016, 2304 | 448 x 288 | 24 |
| Boat on the shore | 1272, 1368 | 880, 1120 | 96 x 240 | 53 |
| Second boat | 1400, 1496 | 928, 1168 | 96 x 240 | 34 |
| Crushed cars, corner | -640, -528 | -2880, -2640 | 112 x 240 | 110 |
| Garbage mountain | -352, 400 | -2520, -2152 | 752 x 368 | 300 |
| The Long Nap | 592, 784 | -2368, -2256 | 192 x 112 | 132 |
| Pump house | 1472, 1728 | -2592, -2336 | 256 x 256 | 136 |
| Fuel tank | 1920, 2048 | -2240, -2112 | 128 x 128 | 88 |
| Motorhome | -2024, -1680 | 1984, 2112 | 344 x 128 | 121 |
| Tent | -2400, -2272 | 2368, 2496 | 128 x 128 | 72 |
| Second tent | -1472, -1344 | 2368, 2464 | 128 x 96 | 72 |
| Picnic table, camp | -2240, -2112 | 1632, 1696 | 128 x 64 | 32 |
| Camp fire | -2240, -2176 | 2240, 2304 | 64 x 64 | 24 |
| Jacob's porch | -360, -280 | -448, -400 | 80 x 48 | 48 |
| Donny's porch | -376, -296 | -1472, -1424 | 80 x 48 | 48 |
| Mrs. Peterson's porch | 480, 560 | -1280, -1232 | 80 x 48 | 48 |
| Barb's porch | 800, 880 | 1552, 1600 | 80 x 48 | 48 |
| Sam Losco's porch | -1536, -1488 | 200, 280 | 48 x 80 | 48 |
| Power pole 1 | 240, 256 | -1656, -1640 | 16 x 16 | 320 |
| Power pole 2 | 240, 256 | -1264, -1248 | 16 x 16 | 320 |
| Power pole 3 | 240, 256 | -752, -736 | 16 x 16 | 320 |
| Power pole 4 | 240, 256 | -24, -8 | 16 x 16 | 320 |
| Power pole 5 | 240, 256 | 560, 576 | 16 x 16 | 320 |
| Power pole 6 | 240, 256 | 1072, 1088 | 16 x 16 | 320 |
| Power pole 7 | 240, 256 | 1584, 1600 | 16 x 16 | 320 |
| Sofa, start trailer | -776, -640 | 272, 312 | 136 x 40 | 36 |
| Kitchen, start trailer | -1016, -904 | 272, 312 | 112 x 40 | 40 |
| Sofa, salon | -616, -520 | 968, 1008 | 96 x 40 | 36 |
| Desk, office | -608, -512 | 1616, 1656 | 96 x 40 | 36 |
| Mixing desk, studio | -680, -584 | -1008, -968 | 96 x 40 | 36 |
| Fridge, start trailer | -904, -864 | 272, 312 | 40 x 40 | 82 |
| Dresser, start trailer | -624, -560 | 136, 160 | 64 x 24 | 40 |
| Bed, start trailer | -320, -264 | 136, 224 | 56 x 88 | 48 |
| Sofa, Julian's addition | -1200, -1104 | 272, 312 | 96 x 40 | 36 |
| Coffee table, start trailer | -744, -672 | 248, 272 | 72 x 24 | 20 |
| Coffee table, Julian's addition | -1184, -1120 | 248, 272 | 64 x 24 | 20 |
| TV table, Julian's addition | -1168, -1104 | -32, -8 | 64 x 24 | 20 |
| Coffee table, studio | -368, -312 | -1104, -1080 | 56 x 24 | 20 |
| Coffee table, salon | -600, -536 | 1008, 1032 | 64 x 24 | 20 |
| Coffee table, Marguerite's | 720, 768 | 1208, 1232 | 48 x 24 | 20 |
| Coffee table, Tyrone's | 512, 584 | -320, -304 | 72 x 16 | 20 |
| Coffee table, Phil's | 512, 584 | -832, -816 | 72 x 16 | 20 |
| Bookcase, Julian's addition | -1208, -1184 | 104, 144 | 24 x 40 | 48 |
| Television, Julian's addition | -1176, -1096 | -56, -32 | 80 x 24 | 60 |
| Speakers, studio | -1016, -984 | -1016, -968 | 32 x 48 | 64 |
| Sofa, studio | -400, -304 | -1144, -1104 | 96 x 40 | 36 |
| Bookcase, office | -320, -280 | 1632, 1656 | 40 x 24 | 48 |
| Bookcase, salon | -1016, -992 | 1000, 1040 | 24 x 40 | 48 |
| Drinks machine | -480, -440 | 1432, 1472 | 40 x 40 | 80 |
| Washing line, Julian's lot | -1200, -1072 | -232, -216 | 128 x 16 | 72 |
| Washing line, behind Tyrone's | 664, 792 | 24, 40 | 128 x 16 | 72 |
| Washing line, end of the lane | 352, 480 | 1872, 1888 | 128 x 16 | 72 |
| Paddling pool, Julian's lot | -1016, -952 | -440, -376 | 64 x 64 | 16 |
| Paddling pool, by the lake | 912, 976 | -1240, -1176 | 64 x 64 | 16 |
| Grill, Julian's lot | -1160, -1136 | -376, -352 | 24 x 24 | 40 |
| Bar | -792, -648 | 64, 128 | 144 x 64 | 80 |
| Weight bench | -552, -464 | 64, 128 | 88 x 64 | 80 |
| Heavy bag | -1016, -960 | 72, 128 | 56 x 56 | 80 |
| Grill, end of the lane | 624, 648 | 2488, 2512 | 24 x 24 | 40 |
| Chairs, Julian's lot | -1208, -1144 | -96, -56 | 64 x 40 | 36 |
| Chairs, lake path | 1400, 1464 | -320, -280 | 64 x 40 | 36 |
| Chairs, shore | 1456, 1520 | 480, 520 | 64 x 40 | 36 |
| Chairs, camp fire | -2168, -2104 | 2320, 2360 | 64 x 40 | 36 |
| Chairs, office yard | -1200, -1136 | 1424, 1464 | 64 x 40 | 36 |
| Bins, entrance road | -448, -400 | 800, 832 | 48 x 32 | 40 |
| Bins, salon | -640, -592 | 1152, 1176 | 48 x 24 | 40 |
| Bins, burger truck | -1712, -1664 | 968, 1000 | 48 x 32 | 40 |
| Bins, lake path | 1440, 1472 | -960, -912 | 32 x 48 | 40 |
| Dumpster, yard across the lane | 584, 640 | 272, 368 | 56 x 96 | 56 |
| Dumpster, behind J-Roc's | -1280, -1224 | -1280, -1184 | 56 x 96 | 56 |
| Dumpster, gate | -2432, -2376 | 1296, 1392 | 56 x 96 | 56 |
| Dumpster, end of the lane | -1200, -1104 | 2496, 2552 | 96 x 56 | 56 |
| Golf cart | -1272, -1104 | -712, -640 | 168 x 72 | 72 |
| Mailboxes | -2184, -2088 | 456, 472 | 96 x 16 | 56 |
| Flagpole | -248, -232 | 1400, 1416 | 16 x 16 | 288 |
| Picnic table, end of the lane | 480, 608 | 2480, 2544 | 128 x 64 | 32 |
| Firewood, camp | -2432, -2384 | 1760, 1856 | 48 x 96 | 40 |
| Kayaks | 1688, 1728 | 1520, 1720 | 40 x 200 | 40 |
| Pallets, power yard | 1856, 1984 | -2864, -2800 | 128 x 64 | 48 |
| Drums, power yard | 1104, 1168 | -2160, -2096 | 64 x 64 | 36 |
| Generator | 2032, 2096 | -2112, -2064 | 64 x 48 | 48 |
| Scrap heap, east | 864, 1016 | -2000, -1864 | 152 x 136 | 72 |
| Crushed cars, west | -640, -528 | -2256, -2016 | 112 x 240 | 110 |
| Pickup, gate | -2424, -2328 | 1064, 1288 | 96 x 224 | 73 |
| Little red car | -1232, -1136 | -1672, -1488 | 96 x 184 | 53 |
| Streetlight 1 | -256, -240 | -736, -720 | 16 x 16 | 248 |
| Streetlight 2 | -256, -240 | 1216, 1232 | 16 x 16 | 248 |
| Streetlight 3 | -608, -592 | 816, 832 | 16 x 16 | 248 |
| Streetlight 4 | 1456, 1472 | -432, -416 | 16 x 16 | 248 |
| Streetlight 5 | -1296, -1280 | 1104, 1120 | 16 x 16 | 248 |
| Streetlight 6 | 240, 256 | 232, 248 | 16 x 16 | 248 |
| Streetlight 7 | -256, -240 | 1840, 1856 | 16 x 16 | 248 |
| Streetlight 8 | -1168, -1152 | -2064, -2048 | 16 x 16 | 248 |
| Streetlight 9 | -720, -704 | -2720, -2704 | 16 x 16 | 248 |
| Yard sale, first table | 448, 560 | 264, 304 | 112 x 40 | 40 |
| Yard sale, second table | 464, 568 | 400, 440 | 104 x 40 | 40 |
| White chairs, row | 512, 608 | -1040, -976 | 96 x 64 | 36 |
| White chairs, behind Marguerite's | 656, 752 | 784, 848 | 96 x 64 | 36 |
| Swing set | 816, 976 | -1712, -1632 | 160 x 80 | 92 |
| Vegetable garden | -800, -608 | -952, -904 | 192 x 48 | 24 |
| Ringside chairs, back | -832, -704 | 2504, 2552 | 128 x 48 | 36 |
| Ringside chairs, front | -832, -704 | 1864, 1912 | 128 x 48 | 36 |
| Lobster traps, shore | 1240, 1400 | 1784, 1848 | 160 x 64 | 52 |
| Lobster traps, dock | 1904, 1984 | 1344, 1376 | 80 x 32 | 36 |
| Fish table | 1584, 1680 | 1800, 1840 | 96 x 40 | 40 |
| Old semi-trailer | 320, 848 | -2008, -1856 | 528 x 152 | 222 |
| Outhouse | -1344, -1288 | 1760, 1816 | 56 x 56 | 96 |
| Camp kitchen | -2080, -1952 | 2496, 2544 | 128 x 48 | 40 |
| Engine on a stand | -344, -296 | -1208, -1160 | 48 x 48 | 48 |
| Bench by the lake | 1440, 1472 | 40, 128 | 32 x 88 | 42 |
| Bench, end of the lane | 608, 696 | 1864, 1896 | 88 x 32 | 42 |
| Spare gas bottles | 1984, 2080 | -2872, -2832 | 96 x 40 | 44 |
| Half a house | -256, 256 | -1056, -896 | 512 x 160 | 176 |
| Fallen spruce | -256, 256 | 1600, 1728 | 512 x 128 | 150 |
| Black coupe | -736, -512 | -256, -168 | 224 x 88 | 58 |
| Bathtub kart | -1104, -992 | -344, -288 | 112 x 56 | 44 |
| Covered car by the bar | -256, -160 | 144, 368 | 96 x 224 | 67 |
| Bread van | -140, 68 | 568, 664 | 208 x 96 | 90 |
| Yellow hatchback | -76, 116 | 416, 512 | 192 x 96 | 53 |
| Red convertible, entrance road | -872, -648 | 736, 832 | 224 x 96 | 44 |
| Burning pickup, row | -42, 182 | -698, -602 | 224 x 96 | 72 |
| Crates, row | 160, 240 | -1736, -1608 | 80 x 128 | 56 |
| Green wagon, office lane | -172, 52 | 1032, 1128 | 224 x 96 | 66 |
| Skip, office lane | 32, 160 | 1344, 1472 | 128 x 128 | 60 |
| Camper van, gate | -2064, -1856 | 736, 832 | 208 x 96 | 112 |
| Wagon, gate | -1744, -1520 | 736, 832 | 224 x 96 | 66 |
| Roadblock, gate | -1888, -1760 | 576, 640 | 128 x 64 | 40 |
| Steel pickup, gate | -1376, -1280 | 864, 1088 | 96 x 224 | 82 |
| Smoker, gate | -1760, -1568 | 1360, 1472 | 192 x 112 | 64 |
| Yellow hatchback, lane | -1360, -1168 | -1952, -1856 | 192 x 96 | 53 |
| Dead sedan, lane | -1136, -912 | -2880, -2792 | 224 x 88 | 56 |
| Boat on a cradle | 1102, 1358 | -108, -12 | 256 x 96 | 60 |
| Net rack, path | 1168, 1296 | -576, -448 | 128 x 128 | 84 |
| Dinghy trailer | 1128, 1352 | -908, -812 | 224 x 96 | 60 |
| Driftwood | 1184, 1344 | -1392, -1296 | 160 x 96 | 48 |
| Traps, path | 1120, 1248 | -1688, -1592 | 128 x 96 | 52 |
| Boat ribs, shore | 1168, 1328 | 480, 608 | 160 x 128 | 84 |
| Net rack, shore | 1120, 1248 | 1360, 1488 | 128 x 128 | 84 |
| Traps, point | 1376, 1504 | 1488, 1584 | 128 x 96 | 52 |
| Bait stand, docks | 656, 784 | 1392, 1456 | 128 x 64 | 84 |
| Announcer's table | -416, -320 | 2144, 2240 | 96 x 96 | 60 |
| Bleachers | -896, -640 | 2448, 2504 | 256 x 56 | 56 |
| Gazebo | -96, 96 | 2448, 2560 | 192 x 112 | 120 |
| Snack camper | -600, -376 | 2440, 2544 | 224 x 104 | 103 |
| Trampoline | 336, 480 | 2336, 2480 | 144 x 144 | 44 |
| Potting bench | 712, 768 | 2080, 2240 | 56 x 160 | 60 |
| Lawn ornament stand | 400, 560 | 2064, 2224 | 160 x 160 | 60 |
| The Nap Room, S wall 1 | -2408, -2232 | -1328, -1320 | 176 x 8 | 104 |
| The Nap Room, N wall 1 | -2408, -2232 | -1144, -1136 | 176 x 8 | 104 |
| The Nap Room, W wall 1 | -2416, -2408 | -1328, -1136 | 8 x 192 | 104 |
| The Nap Room, E wall 1 | -2232, -2224 | -1328, -1280 | 8 x 48 | 104 |
| The Nap Room, E wall 2 | -2232, -2224 | -1184, -1136 | 8 x 48 | 104 |
| The Snack Bar, S wall 1 | -2200, -2040 | -1616, -1608 | 160 x 8 | 104 |
| The Snack Bar, N wall 1 | -2200, -2168 | -1464, -1456 | 32 x 8 | 104 |
| The Snack Bar, N wall 2 | -2072, -2040 | -1464, -1456 | 32 x 8 | 104 |
| The Snack Bar, W wall 1 | -2208, -2200 | -1616, -1456 | 8 x 160 | 104 |
| The Snack Bar, E wall 1 | -2040, -2032 | -1616, -1456 | 8 x 160 | 104 |
| Zoomies, S wall 1 | -1848, -1688 | -1616, -1608 | 160 x 8 | 104 |
| Zoomies, N wall 1 | -1848, -1816 | -1464, -1456 | 32 x 8 | 104 |
| Zoomies, N wall 2 | -1720, -1688 | -1464, -1456 | 32 x 8 | 104 |
| Zoomies, W wall 1 | -1856, -1848 | -1616, -1456 | 8 x 160 | 104 |
| Zoomies, E wall 1 | -1688, -1680 | -1616, -1456 | 8 x 160 | 104 |
| Spa Day, S wall 1 | -1624, -1464 | -1296, -1288 | 160 x 8 | 104 |
| Spa Day, N wall 1 | -1624, -1464 | -1128, -1120 | 160 x 8 | 104 |
| Spa Day, W wall 1 | -1632, -1624 | -1296, -1256 | 8 x 40 | 104 |
| Spa Day, W wall 2 | -1632, -1624 | -1160, -1120 | 8 x 40 | 104 |
| Spa Day, E wall 1 | -1464, -1456 | -1296, -1120 | 8 x 176 | 104 |
| Time Out, S wall 1 | -1720, -1688 | -672, -664 | 32 x 8 | 104 |
| Time Out, S wall 2 | -1592, -1560 | -672, -664 | 32 x 8 | 104 |
| Time Out, N wall 1 | -1720, -1560 | -520, -512 | 160 x 8 | 104 |
| Time Out, W wall 1 | -1728, -1720 | -672, -512 | 8 x 160 | 104 |
| Time Out, E wall 1 | -1560, -1552 | -672, -512 | 8 x 160 | 104 |
| Hoop 1, left stand | -1904, -1872 | -648, -632 | 32 x 16 | 92 |
| Hoop 1, right stand | -1760, -1728 | -648, -632 | 32 x 16 | 92 |
| Hoop 2, left stand | -1808, -1776 | -1312, -1296 | 32 x 16 | 92 |
| Hoop 2, right stand | -1664, -1632 | -1312, -1296 | 32 x 16 | 92 |
| Hoop 3, left stand | -2224, -2184 | -1328, -1312 | 40 x 16 | 92 |
| Hoop 3, right stand | -2072, -2032 | -1328, -1312 | 40 x 16 | 92 |
| Hoop 4, left stand | -2032, -2000 | -1544, -1528 | 32 x 16 | 92 |
| Hoop 4, right stand | -1888, -1856 | -1544, -1528 | 32 x 16 | 92 |
| Jump 1, first post | -1904, -1896 | -760, -744 | 8 x 16 | 50 |
| Jump 1, second post | -1776, -1768 | -760, -744 | 8 x 16 | 50 |
| Jump 2, first post | -2320, -2312 | -656, -640 | 8 x 16 | 50 |
| Jump 2, second post | -2200, -2192 | -656, -640 | 8 x 16 | 50 |
| Jump 3, first post | -1456, -1448 | -1152, -1136 | 8 x 16 | 50 |
| Jump 3, second post | -1352, -1344 | -1152, -1136 | 8 x 16 | 50 |
| Jump 4, first post | -2128, -2112 | -1792, -1784 | 16 x 8 | 50 |
| Jump 4, second post | -2128, -2112 | -1624, -1616 | 16 x 8 | 50 |
| Jump 5, first post | -1928, -1920 | -1000, -984 | 8 x 16 | 50 |
| Jump 5, second post | -1784, -1776 | -1000, -984 | 8 x 16 | 50 |
| Jump 6, first post | -1536, -1528 | -136, -120 | 8 x 16 | 50 |
| Jump 6, second post | -1416, -1408 | -136, -120 | 8 x 16 | 50 |
| Play tunnel, west side | -1408, -1392 | -224, -32 | 16 x 192 | 110 |
| Play tunnel, east side | -1296, -1280 | -224, -32 | 16 x 192 | 110 |
| Arch, west post | -1536, -1528 | 296, 304 | 8 x 8 | 208 |
| Arch, east post | -1288, -1280 | 296, 304 | 8 x 8 | 208 |
| Giant can of cat food | -2032, -1808 | -1336, -1128 | 224 x 208 | 200 |
| Ramps | -2072, -1928 | -1016, -968 | 144 x 48 | 92 |
| The Sandbox | -1776, -1632 | -1008, -864 | 144 x 144 | 104 |
| Check-in desk | -1392, -1344 | -680, -560 | 48 x 120 | 124 |
| Weave poles | -1456, -1440 | -1048, -920 | 16 x 128 | 54 |
| Giant ball of yarn | -1576, -1496 | -1480, -1400 | 80 x 80 | 116 |
| Giant mouse | -2240, -2144 | -496, -440 | 96 x 56 | 68 |
| Catnip patch | -2432, -2320 | -704, -584 | 112 x 120 | 60 |
| Cat Bus | -2432, -2304 | -912, -816 | 128 x 96 | 54 |
| Tractor | -2432, -2336 | -1088, -944 | 96 x 144 | 105 |
| The High-Rise | -2432, -2336 | -1528, -1384 | 96 x 144 | 180 |
| Cat stands | -2432, -2376 | -1760, -1528 | 56 x 232 | 100 |
| Yarn pile | -2432, -2360 | -560, -488 | 72 x 72 | 90 |
| Winners' podium | -1992, -1896 | -1792, -1752 | 96 x 40 | 60 |
| Judges' table | -1536, -1440 | -1792, -1728 | 96 x 64 | 60 |
| Cat bunks | -2408, -2320 | -1320, -1280 | 88 x 40 | 40 |
| Snack counter | -2200, -2112 | -1608, -1568 | 88 x 40 | 60 |
| Cat wheel | -1848, -1808 | -1608, -1520 | 40 x 88 | 84 |
| Toy bin | -1728, -1688 | -1608, -1520 | 40 x 88 | 40 |
| Tin bath | -1504, -1464 | -1288, -1200 | 40 x 88 | 40 |
| Naughty step | -1720, -1632 | -560, -520 | 88 x 40 | 44 |
| Back Forty fence, north left | 640, 768 | -2600, -2584 | 128 x 16 | 72 |
| Back Forty fence, north right | 896, 1024 | -2600, -2584 | 128 x 16 | 72 |
| Bar shack | 880, 1008 | -2872, -2808 | 128 x 64 | 100 |
| Truck seat sofa | 688, 816 | -2872, -2824 | 128 x 48 | 40 |
| Burn barrel | 792, 824 | -2736, -2704 | 32 x 32 | 40 |
| Car on its nose | 560, 784 | -2456, -2368 | 224 x 88 | 96 |
| Bags by the sleeper | 784, 848 | -2384, -2256 | 64 x 128 | 60 |
| Steel pickup, dump | 592, 816 | -2256, -2160 | 224 x 96 | 82 |
| Bags, behind High Rent west | -480, -160 | -2880, -2816 | 320 x 64 | 64 |
| Bags, behind High Rent east | 224, 544 | -2880, -2816 | 320 x 64 | 64 |
| Crushed cars, north | -496, -256 | -1968, -1856 | 240 x 112 | 110 |
| Bags, west gate | -640, -560 | -2624, -2480 | 80 x 144 | 56 |
| Randy's porch | -904, -824 | -2320, -2272 | 80 x 48 | 48 |
| Copper still | 1440, 1664 | -2880, -2768 | 224 x 112 | 110 |
| Crates, power yard | 1232, 1360 | -2368, -2240 | 128 x 128 | 72 |
| Log wall | -1760, -1568 | 1712, 1776 | 192 x 64 | 60 |
| Camp tree 1 | -2136, -2112 | 1816, 1840 | 24 x 24 | 320 |
| Camp tree 2 | -1520, -1496 | 1904, 1928 | 24 x 24 | 320 |
| Camp tree 3 | -2208, -2184 | 2112, 2136 | 24 x 24 | 320 |
| Camp tree 4 | -1848, -1824 | 2256, 2280 | 24 x 24 | 320 |
| Camp tree 5 | -1632, -1608 | 2384, 2408 | 24 x 24 | 320 |
| Camp tree 6 | -1448, -1424 | 1632, 1656 | 24 x 24 | 320 |
| Goal, Ice Box | -1912, -1880 | -2208, -2144 | 32 x 64 | 44 |
| Washing machines | -1560, -1240 | -2536, -2504 | 320 x 32 | 48 |
| Dryers | -1312, -1056 | -2680, -2648 | 256 x 32 | 72 |
| Snack machine, Suds | -880, -840 | -2680, -2640 | 40 x 40 | 80 |
| Pop machine, Suds | -880, -840 | -2632, -2592 | 40 x 40 | 80 |
| Gum machine, Suds | -880, -840 | -2584, -2544 | 40 x 40 | 80 |
| Hammock chair, High Rent | 144, 208 | -2856, -2824 | 64 x 32 | 50 |
| Paint cans, High Rent | -120, -56 | -2856, -2832 | 64 x 24 | 40 |
| Sofa, Tyrone's | 480, 616 | -304, -264 | 136 x 40 | 36 |
| Television, Tyrone's | 504, 584 | -440, -416 | 80 x 24 | 60 |
| Bed, Tyrone's | 960, 1016 | -368, -280 | 56 x 88 | 48 |
| Kitchen, Tyrone's | 840, 952 | -440, -400 | 112 x 40 | 40 |
| Snack machine, Tyrone's | 280, 320 | -304, -264 | 40 x 40 | 80 |
| Sofa, Phil's | 480, 616 | -816, -776 | 136 x 40 | 36 |
| Kitchen, Phil's | 640, 752 | -952, -912 | 112 x 40 | 40 |
| Fridge, Phil's | 752, 792 | -952, -912 | 40 x 40 | 82 |
| Television, Phil's | 504, 584 | -952, -928 | 80 x 24 | 60 |
| Sofa, Marguerite's | 632, 768 | 1232, 1272 | 136 x 40 | 36 |
| Bookcase, Marguerite's | 616, 680 | 1096, 1120 | 64 x 24 | 48 |
| Bed, Marguerite's | 960, 1016 | 1136, 1224 | 56 x 88 | 48 |
| Pop machine, Marguerite's | 560, 600 | 1232, 1272 | 40 x 40 | 80 |
<!-- sizes:end -->

## Where the sizes come from

Sizes follow the [Black Ops 3 scale standards](https://www.3dmappers.com/forum/tutorials-and-helpful-information/1514-black-ops-3-scale-standards). Spawn types follow the [UGX-Mods guide](https://wiki.ugx-mods.com/Modding/Black-Ops-3-Modtools/Mapping/Adding-Zombie-Spawners-Risers-and-Window-Barriers). Both get checked against the stock files once the Mod Tools are installed.

The picture, 3D version, text map and tables are made by `tools/layout.py`, which also tests the layout: every door joins the right two areas, nothing is sealed off, every loop can be run, and every spawn can reach the players. To change something, edit the numbers in that file and run `py tools/layout.py`. Don't edit those parts here by hand.
