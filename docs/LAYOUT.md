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
- **Window spawn:** a zombie tears the boards off a window and climbs out of a trailer you can't enter. Players can rebuild the boards for points. There are none in the trailers you can go into.

## Based on the real park

This follows the season 3 Sunnyvale in our aerial photo: one road in, a T-junction, a lane with trailers end-on to it on both sides, a lake down one side and a turnaround at the far end. The real lane is about twice as long. Ours is shortened so nothing is a long, empty run. Bubbles' Field is where the woods are in the photo.

## Built for training zombies

Training means running in a circle so every zombie ends up behind you in one line. For that you need room, something to run around, and a way out. So:

- Every area has at least two ways out once its doors are open.
- Every area has its own loop. Two are wide open circles. The rest go around something solid.
- Six long laps link the areas together, so you can keep moving through the whole map.

A test bot ran every loop for 90 seconds with 24 zombies after it, the most the 3D version lets out. In both open circles, it got all 24 into one line and wasn't hit once after the first half minute. The long lake loop and the north and south laps were nearly as good. Loops around small things, like the boats or Ricky's car, are for early rounds, because fast zombies can cut the corner. That was the plan of 27 December. The campground and power yard are newer, so the bot hasn't run those two.

<!-- loops:start -->
| Loop | Where | Length | Narrowest spot |
|---|---|---|---|
| 1 | Around Ricky's car. Julian's | 1140 units, about 29 m | 96 |
| 2 | Over the bar deck and round the lot. Julian's | 2180 units, about 55 m | 96 |
| 3 | Around Phil Collins'. Trailer Row | 2960 units, about 75 m | 208 |
| 4 | The long lake loop. Trailer Row | 3820 units, about 97 m | 160 |
| 5 | Around J-Roc's. Trailer Row | 3060 units, about 78 m | 120 |
| 6 | Open circle in Bubbles' Field. Bubbles' Field | 2430 units, about 62 m | 896 |
| 7 | Around the guest shed. Bubbles' Field | 2000 units, about 51 m | 128 |
| 8 | Around the burger RV. Front Gate | 2350 units, about 60 m | 216 |
| 9 | Around Barb's flower bed. Supervisor's Office | 2180 units, about 55 m | 224 |
| 16 | Around the mattress ring. Supervisor's Office | 2050 units, about 52 m | 152 |
| 10 | Around the boats. The Docks | 1980 units, about 50 m | 232 |
| 11 | Around the junk pile. The Dump | 2380 units, about 61 m | 336 |
| 12 | Open circle at the Dump. The Dump | 2430 units, about 62 m | 856 |
| 14 | Around the pump house. Lahey's Still | 1790 units, about 46 m | 288 |
| 15 | Around the motorhome. The Campground | 1660 units, about 42 m | 360 |
| 13 | Through J-Roc's studio (a shortcut, not a loop). Trailer Row | 1030 units, about 26 m | 96 |
| 17 | Through the guest shed (a shortcut, not a loop). Bubbles' Field | 460 units, about 12 m | 64 |
| 18 | Over the mattress ring (a shortcut, not a loop). Supervisor's Office | 610 units, about 15 m | 96 |
| N | North lap. Julian's, Front Gate, Supervisor's Office | 3890 units, about 99 m | 112 |
| W | West lap. Julian's, Trailer Row, Bubbles' Field, Front Gate | 5950 units, about 151 m | 112 |
| E | Lake lap. Julian's, Trailer Row, The Docks, Supervisor's Office | 6470 units, about 164 m | 208 |
| S | South lap. Trailer Row, The Dump, Bubbles' Field | 5880 units, about 149 m | 200 |
| C | Campground lap. Julian's, Front Gate, The Campground, Supervisor's Office | 6780 units, about 172 m | 112 |
| P | Power lap. Trailer Row, The Dump, Lahey's Still | 6270 units, about 159 m | 192 |
<!-- loops:end -->

The game's own guideline is at least 160 wide for a lane you fight in, with short pinch points down to 96.

## The areas

**Julian's (`start_zone`).** Players start in the driveway, facing a long raised deck with a bar and a small gym on it, and the car on their left. Steps at each end of the deck make it part of a loop. You can look and shoot out of the trailer through four windows: the bar's hatch, the bedroom, the end facing the lane, and the back, over a wire fence onto the entrance road. You can go in by the deck and out through the addition. A Pack-a-Punch waits inside, but it needs the power. No zombies come in through the trailer's own windows. Three doors lead out, all the same price, so the first choice is yours.

**Trailer Row (`row_zone`).** The long lane by the lake. The gaps between the lake-side trailers join the lane to the shore path, so you can loop around one trailer or two. J-Roc's studio is a shortcut through the middle of the west side.

**Front Gate (`gate_zone`).** The entrance, with the Sunnyvale sign and Mr. Lahey's car stuck in the gate. A burger RV and its tables sit in the middle of the lot.

**Bubbles' Field (`field_zone`).** The biggest open space, and the main training spot. A guest shed in one corner has a doorway at each end, so you can run straight through it. Two smaller sheds stand beside it.

**Supervisor's Office (`office_zone`).** Mr. Lahey's trailer has a door at each end and a mystery box spot inside. Lucy and Sarah's salon is across the yard. The lane ends in a turning circle around Barb's flower bed. Beside it is a wrestling ring made of mattresses, with steps on two sides, so you can go round it or over it.

**The Docks (`docks_zone`).** The quiet end of the shore. The narrowest loop on the map, and a dock with only one way off.

**The Dump (`dump_zone`).** A wide gravel yard. The west side is open for training. The junk pile and Ray's sleeper cab are at the east end.

**The Campground (`camp_zone`).** A clearing in the woods between the gate and the end of the lane, with an old motorhome to run around.

**Lahey's Still (`still_zone`).** A walled yard behind the Dump with the power switch on the back of the pump house, and a second Pack-a-Punch. It takes at least three doors to get here. Door 14 opens only from inside, and makes a short way back to the lake path.

## Doors

<!-- doors:start -->
| Door | Joins | Cost |
|---|---|---|
| 1 | Julian's and Trailer Row | 750 points |
| 2 | Julian's and Supervisor's Office | 750 points |
| 3 | Julian's and Front Gate | 750 points |
| 4 | Front Gate and Bubbles' Field | 1000 points |
| 5 | Trailer Row and Bubbles' Field | 1000 points |
| 6 | Trailer Row and The Dump | 1000 points |
| 7 | Bubbles' Field and The Dump | 1000 points |
| 8 | Supervisor's Office and The Docks | 1000 points |
| 9 | The Docks and Trailer Row | 1000 points |
| 10 | Front Gate and Supervisor's Office | 1000 points |
| 11 | The Dump and Lahey's Still | 1250 points |
| 12 | Front Gate and The Campground | 1000 points |
| 13 | The Campground and Supervisor's Office | 1000 points |
| 14 | Trailer Row and Lahey's Still | 750 points, only from Lahey's Still |
<!-- doors:end -->

The prices are a starting point. Players should start with 500 points, so a 750 door takes a few kills. We'll adjust them after you've played it.

## Text map

Each square is 128 x 128 units. The numbers are the south edge (Y) and west edge (X) of the squares.

<!-- map:start -->
```text
  2560 |                                                                ~~~~~~~~~~~~
  2432 |  ..................................................            ~~~~~~~~~~~~
  2304 |  ..................13..............................            ~~~~~~~~~~~~
  2176 |  ..................13..............oooooooo........            ~~~~~~~~~~~~
  2048 |  ..................13..............oooooooo........            ~~~~~~~~~~~~
  1920 |  ..................................................            ~~~~~~~~~~~~
  1792 |  ..................................................    ............~~~~~~~~
  1664 |  ..........................................############............~~~~~~~~
  1536 |  ..................    LLLLLLLLLLLL........D8##########............~~~~~~~~
  1408 |  ......1212........10..LLLLLLLLLLLL........D8..............................
  1280 |  ..................10......................D8..............................
  1152 |  ....BBBBBBBB......10......................############............~~~~~~~~
  1024 |  ....BBBBBBBB......    SSSSSSSSSSSS........############....oo......~~~~~~~~
   896 |  ..................    SSSSSSSSSSSS........      ..........oo......~~~~~~~~
   768 |  ..................D3..............D2D2D2D2      ..................~~~~~~~~
   640 |  ..................D3......................############............~~~~~~~~
   512 |  ..................D3......................############........~~~~~~~~~~~~
   384 |####..####..####D4D4D3............................      ........~~~~~~~~~~~~
   256 |####  ####  ####....JJJJJJJJJJJJJJJJ..............      D9D9D9D9~~~~~~~~~~~~
   128 |####  ####  ####....JJJJJJJJJJJJJJJJ........############........~~~~~~~~~~~~
     0 |####  ####  ####....JJJJ....................############........~~~~~~~~~~~~
  -128 |####  ####  ####....JJJJ..........P*........      ..............~~~~~~~~~~~~
  -256 |####  ####  ####............................      ..............~~~~~~~~~~~~
  -384 |####..####..####............................############........~~~~~~~~~~~~
  -512 |  ..................    ############D1D1D1D1############........~~~~~~~~~~~~
  -640 |  ..................    ############............................~~~~~~~~~~~~
  -768 |  ........BB......D5............................................~~~~~~~~~~~~
  -896 |  ........BB......D5........................############........~~~~~~~~~~~~
 -1024 |  ................D5....RRRRRRRRRRRR........############........~~~~~~~~~~~~
 -1152 |  ......................RRRRRRRRRRRR............................~~~~~~~~~~~~
 -1280 |  ..............................................................~~~~~~~~~~~~
 -1408 |  ..........................................############........~~~~~~~~~~~~
 -1536 |  ......................############........############........~~~~~~~~~~~~
 -1664 |  ..................    ############............................~~~~~~~~~~~~
 -1792 |  ..................                ............................~~~~~~~~~~~~
 -1920 |        ..D7D7D7....................D6D6D6D6............  1414
 -2048 |        ................................................  ....
 -2176 |        ..................................................................
 -2304 |        oooooo..............oooooooooo....................................
 -2432 |        oooooo..............oooooooooo......oooooo......11................
 -2560 |        oooooo..............oooooooooo..................11................
 -2688 |        ..................................................................
 -2816 |        ..................................................................
 -2944 |        ..................................................................
     Y +|-------|-------|-------|-------|-------|-------|-------|-------|-------|
     X  -2560   -2048   -1536   -1024   -512    0       512     1024    1536    2048
```
<!-- map:end -->

| Mark | Meaning | Mark | Meaning |
|---|---|---|---|
| `..` | Open ground | `D1` to `11` | Doors |
| `JJ` | Julian's trailer | `CC` | Ricky's car and Lahey's car |
| `RR` | J-Roc's | `BB` | The small sheds and the burger RV |
| `LL` | Lahey and Randy's | `oo` | Junk to run around |
| `SS` | Lucy and Sarah's salon | `##` | Closed trailer |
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
| A5 | Julian's | Ground | Entrance road, by Door 3 | -1144, 768 |
| A6 | Julian's | Ground | In front of Cory and Trevor's | 176, 704 |
| W4 | Trailer Row | Window | Out of the back of Jacob's | -640, -560 |
| W5 | Trailer Row | Window | Out of Donny's, behind J-Roc's | -800, -1552 |
| W6 | Trailer Row | Window | Out of Phil Collins' | 448, -880 |
| W7 | Trailer Row | Window | Out of Mrs. Peterson's | 768, -1360 |
| W8 | Trailer Row | Window | Out of the back of Tyrone's | 832, -368 |
| B1 | Trailer Row | Ground | South end of the lane | 176, -1696 |
| B2 | Trailer Row | Ground | Beside Tyrone's | 944, -608 |
| B3 | Trailer Row | Ground | North end of the lake path | 1392, 160 |
| B4 | Trailer Row | Ground | South end of the lake path | 1424, -1696 |
| B5 | Trailer Row | Ground | Behind J-Roc's | -1192, -1392 |
| B6 | Trailer Row | Ground | Yard behind Tyrone's | 736, -96 |
| B7 | Trailer Row | Ground | Beside J-Roc's | -528, -760 |
| W9 | Front Gate | Window | Out of the rental trailer | -2016, 368 |
| C1 | Front Gate | Ground | Beside the Sunnyvale sign | -2320, 896 |
| C2 | Front Gate | Ground | East side of the lot | -1376, 912 |
| C3 | Front Gate | Ground | West side of the lot | -2240, 1400 |
| C4 | Front Gate | Ground | Behind the burger RV | -1568, 1376 |
| C5 | Front Gate | Ground | South side of the entrance road | -1824, 544 |
| W10 | Bubbles' Field | Window | Out of the back end of Sam Losco's | -1632, -240 |
| W11 | Bubbles' Field | Window | Out of the side of Sam Losco's, onto the path | -1616, 64 |
| D1 | Bubbles' Field | Ground | North-west corner | -2336, -416 |
| D2 | Bubbles' Field | Ground | South-east corner | -1440, -1696 |
| D3 | Bubbles' Field | Ground | South-west corner | -2336, -1696 |
| D4 | Bubbles' Field | Ground | North-east corner | -1440, -480 |
| D5 | Bubbles' Field | Ground | Among Ricky's plants | -1888, -416 |
| D6 | Bubbles' Field | Ground | By the trees | -2336, -1056 |
| D7 | Bubbles' Field | Ground | On the path | -1408, 240 |
| W12 | Supervisor's Office | Window | Out of Marguerite's, onto the lane | 336, 1184 |
| E1 | Supervisor's Office | Ground | Behind the office | -1120, 1760 |
| E2 | Supervisor's Office | Ground | Behind the mattress ring | -704, 2448 |
| E3 | Supervisor's Office | Ground | North-east corner | 672, 2336 |
| E4 | Supervisor's Office | Ground | Beside Barb's | 672, 1952 |
| E5 | Supervisor's Office | Ground | Yard, by Door 10 | -1136, 1312 |
| E6 | Supervisor's Office | Ground | South end of the lane | 160, 1008 |
| W13 | The Docks | Window | Out of Barb's | 640, 1680 |
| W14 | The Docks | Window | Out of the back of Marguerite's | 832, 1168 |
| F1 | The Docks | Ground | South end of the shore | 1440, 416 |
| F2 | The Docks | Ground | Yard behind Marguerite's | 704, 880 |
| F3 | The Docks | Ground | North end of the shore | 1120, 1760 |
| F4 | The Docks | Ground | Water's edge | 1648, 1760 |
| F5 | The Docks | Ground | Between Barb's and Marguerite's | 448, 1440 |
| G1 | The Dump | Ground | North-west corner | -1952, -1952 |
| G2 | The Dump | Ground | South-west corner | -1952, -2784 |
| G3 | The Dump | Ground | North-east corner | 928, -1952 |
| G4 | The Dump | Ground | South-east corner | 928, -2784 |
| G5 | The Dump | Ground | By the old headstones | -416, -2784 |
| G6 | The Dump | Ground | North side, by the barrels | -1312, -1920 |
| G7 | The Dump | Ground | South side | 128, -2784 |
| S1 | Lahey's Still | Ground | South-west corner | 1184, -2784 |
| S2 | Lahey's Still | Ground | South-east corner | 2016, -2784 |
| S3 | Lahey's Still | Ground | North side | 1600, -2144 |
| S4 | Lahey's Still | Ground | Behind the pump house | 1600, -2784 |
| H1 | The Campground | Ground | West side, by the trees | -2352, 2144 |
| H2 | The Campground | Ground | East side | -1360, 1936 |
| H3 | The Campground | Ground | South-west corner | -2352, 1616 |
| H4 | The Campground | Ground | South-east corner | -1360, 1616 |
| H5 | The Campground | Ground | North side | -1856, 2464 |
<!-- spawns:end -->

## Perks, power and the box

<!-- items:start -->
| What | Area | X, Y |
|---|---|---|
| Quick Revive | Julian's | -600, 108 |
| Mystery box, first spot | Julian's | -1144, 288 |
| Mystery box spot | Trailer Row | 984, -80 |
| Double Tap | Front Gate | -1304, 1080 |
| Stamin-Up | Bubbles' Field | -2408, -776 |
| Mystery box spot | Bubbles' Field | -1376, -1296 |
| Mystery box spot | Supervisor's Office | -1000, 1568 |
| Mule Kick | Supervisor's Office | 744, 2104 |
| Speed Cola | The Docks | 1048, 1184 |
| Mystery box spot | The Docks | 2208, 1408 |
| Juggernog | The Dump | 1000, -2240 |
| Mystery box spot | The Dump | -1328, -2856 |
| Pack-a-Punch | Julian's | -388, 286 |
| Power switch | Lahey's Still | 1736, -2464 |
| Second Pack-a-Punch | Lahey's Still | 2064, -2464 |
| Deadshot | The Campground | -2408, 2048 |
| Mystery box spot | The Campground | -1600, 2536 |
<!-- items:end -->

Juggernog is at the far end on purpose, so there's a reason to open up the map.

## Guns on the walls

Four assault rifles, three SMGs and a shotgun, spread out so every new area has one. The Still and the Dump have none: they get Pack-a-Punch and Juggernog. The mystery box can give you others. Prices are the game's own.

<!-- guns:start -->
| Gun | Type | Cost | Area | Where |
|---|---|---|---|---|
| Sheiva | Assault rifle | 500 | Julian's | Across the lane, on the end of Cory and Trevor's |
| KRM-262 | Shotgun | 750 | Julian's | Front of Julian's |
| Kuda | SMG | 1250 | Trailer Row | On the end of Jacob's, just past Door 1 |
| KN-44 | Assault rifle | 1400 | Trailer Row | On the end of Mrs. Peterson's |
| Vesper | SMG | 1250 | Front Gate | On the end of Sam Losco's, by Door 4 |
| M8A7 | Assault rifle | 1500 | Bubbles' Field | On the back end of the rental trailer |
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
| Julian's deck | -1024, -832 | -64, 128 | 192 x 192 | 48 |
| Bar deck | -832, -448 | -64, 128 | 384 x 192 | 48 |
| Guest shed floor | -2184, -1912 | -824, -616 | 272 x 208 | 16 |
| Mattress ring | -896, -640 | 2064, 2320 | 256 x 256 | 48 |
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
| Ricky's car | -672, -448 | -304, -208 | 224 x 96 | 56 |
| Tyrone's car | 160, 256 | -256, -32 | 96 x 224 | 66 |
| Hockey net, west | -1152, -1104 | 592, 688 | 48 x 96 | 48 |
| Hockey net, east | -448, -400 | 592, 688 | 48 x 96 | 48 |
| Picnic table, yard | 448, 576 | 512, 576 | 128 x 64 | 32 |
| Phil's taxi | 160, 256 | -976, -752 | 96 x 224 | 63 |
| Roc Pile van | -576, -368 | -1248, -1152 | 208 x 96 | 90 |
| Picnic table, row | 512, 640 | -512, -448 | 128 x 64 | 32 |
| Boat on a trailer | 632, 888 | -1056, -960 | 256 x 96 | 70 |
| Couch and fridge | 512, 704 | -1792, -1728 | 192 x 64 | 60 |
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
| Picnic table, gate east | -1408, -1280 | 1408, 1472 | 128 x 64 | 32 |
| Picnic table, gate west | -2432, -2304 | 1408, 1472 | 128 x 64 | 32 |
| Guest shed, west wall | -2192, -2184 | -832, -608 | 8 x 224 | 112 |
| Guest shed, east wall | -1912, -1904 | -832, -608 | 8 x 224 | 112 |
| Guest shed, front left | -2184, -2096 | -832, -824 | 88 x 8 | 112 |
| Guest shed, front right | -2000, -1912 | -832, -824 | 88 x 8 | 112 |
| Guest shed, back left | -2184, -2008 | -616, -608 | 176 x 8 | 112 |
| Guest shed, back right | -1944, -1912 | -616, -608 | 32 x 8 | 112 |
| Bunk bed | -2184, -2104 | -656, -616 | 80 x 40 | 76 |
| Shelves | -1936, -1912 | -800, -704 | 24 x 96 | 76 |
| Camp stove | -2184, -2144 | -808, -752 | 40 x 56 | 40 |
| Shed number two | -1880, -1784 | -832, -736 | 96 x 96 | 104 |
| Shed number three | -1880, -1784 | -712, -616 | 96 x 96 | 104 |
| Bean fire | -2408, -2360 | -560, -512 | 48 x 48 | 24 |
| Shopping carts | -2432, -2304 | -1008, -912 | 128 x 96 | 40 |
| Tractor | -2432, -2336 | -1264, -1120 | 96 x 144 | 105 |
| Barb's flower bed | -224, 224 | 2016, 2304 | 448 x 288 | 24 |
| Barb's car | 160, 256 | 1600, 1792 | 96 x 192 | 53 |
| Boat on the shore | 1272, 1368 | 880, 1120 | 96 x 240 | 53 |
| Second boat | 1400, 1496 | 928, 1168 | 96 x 240 | 34 |
| Scrap cars | -2048, -1728 | -2496, -2240 | 320 x 256 | 110 |
| Junk pile | -704, -128 | -2496, -2240 | 576 x 256 | 150 |
| Ray's sleeper cab | 312, 584 | -2448, -2304 | 272 x 144 | 168 |
| Pump house | 1472, 1728 | -2592, -2336 | 256 x 256 | 136 |
| Fuel tank | 1920, 2048 | -2240, -2112 | 128 x 128 | 88 |
| Motorhome | -2024, -1680 | 1984, 2112 | 344 x 128 | 121 |
| Tent | -2400, -2272 | 2368, 2496 | 128 x 128 | 72 |
| Second tent | -1472, -1344 | 2368, 2464 | 128 x 96 | 72 |
| Picnic table, camp | -2240, -2112 | 1632, 1696 | 128 x 64 | 32 |
| Camp fire | -2240, -2176 | 2240, 2304 | 64 x 64 | 24 |
| Jacob's porch | -480, -400 | -448, -400 | 80 x 48 | 48 |
| Donny's porch | -376, -296 | -1472, -1424 | 80 x 48 | 48 |
| Phil Collins' porch | 560, 640 | -768, -720 | 80 x 48 | 48 |
| Mrs. Peterson's porch | 480, 560 | -1280, -1232 | 80 x 48 | 48 |
| Tyrone's porch | 896, 976 | -256, -208 | 80 x 48 | 48 |
| Barb's porch | 800, 880 | 1552, 1600 | 80 x 48 | 48 |
| Marguerite's porch | 864, 944 | 1280, 1328 | 80 x 48 | 48 |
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
| Speakers, studio | -1016, -984 | -1016, -968 | 32 x 48 | 64 |
| Sofa, studio | -512, -416 | -1008, -968 | 96 x 40 | 36 |
| Bookcase, office | -320, -280 | 1632, 1656 | 40 x 24 | 48 |
| Bookcase, salon | -1016, -992 | 1000, 1040 | 24 x 40 | 48 |
| Drinks machine | -480, -440 | 1432, 1472 | 40 x 40 | 80 |
| Washing line, Julian's lot | -1200, -1072 | -232, -216 | 128 x 16 | 72 |
| Washing line, behind Tyrone's | 664, 792 | 24, 40 | 128 x 16 | 72 |
| Washing line, end of the lane | 352, 480 | 1872, 1888 | 128 x 16 | 72 |
| Paddling pool, Julian's lot | -1016, -952 | -440, -376 | 64 x 64 | 16 |
| Paddling pool, by the lake | 912, 976 | -1240, -1176 | 64 x 64 | 16 |
| Grill, Julian's lot | -1064, -1040 | -360, -336 | 24 x 24 | 40 |
| Bar | -792, -648 | 64, 128 | 144 x 64 | 80 |
| Weight bench | -552, -464 | 64, 128 | 88 x 64 | 80 |
| Heavy bag | -1016, -960 | 72, 128 | 56 x 56 | 80 |
| Grill, end of the lane | 624, 648 | 2488, 2512 | 24 x 24 | 40 |
| Chairs, Julian's lot | -640, -576 | -440, -400 | 64 x 40 | 36 |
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
| Firewood, field | -2432, -2384 | -1424, -1296 | 48 x 128 | 40 |
| Firewood, camp | -2432, -2384 | 1760, 1856 | 48 x 96 | 40 |
| Kayaks | 1688, 1728 | 1520, 1720 | 40 x 200 | 40 |
| Pallets, power yard | 1856, 1984 | -2864, -2800 | 128 x 64 | 48 |
| Drums, power yard | 1104, 1168 | -2160, -2096 | 64 x 64 | 36 |
| Generator | 2032, 2096 | -2112, -2064 | 64 x 48 | 48 |
| Old appliances | -816, -656 | -2872, -2832 | 160 x 40 | 40 |
| Scrap heap, east | 640, 800 | -2872, -2776 | 160 x 96 | 72 |
| Scrap heap, west | -1712, -1552 | -2872, -2784 | 160 x 88 | 64 |
| Drums, dump | -976, -880 | -1920, -1864 | 96 x 56 | 36 |
| Tires, dump | 896, 1016 | -2872, -2824 | 120 x 48 | 40 |
| Pickup, gate | -2424, -2328 | 1064, 1288 | 96 x 224 | 73 |
| Wreck, dump | -1048, -824 | -2872, -2776 | 224 x 96 | 56 |
| Little red car | -1232, -1136 | -1672, -1488 | 96 x 184 | 53 |
| Streetlight 1 | -256, -240 | -912, -896 | 16 x 16 | 248 |
| Streetlight 2 | -256, -240 | 1216, 1232 | 16 x 16 | 248 |
| Streetlight 3 | -752, -736 | 816, 832 | 16 x 16 | 248 |
| Streetlight 4 | 1456, 1472 | -432, -416 | 16 x 16 | 248 |
| Streetlight 5 | -1296, -1280 | 960, 976 | 16 x 16 | 248 |
| Streetlight 6 | 240, 256 | 232, 248 | 16 x 16 | 248 |
| Streetlight 7 | -256, -240 | 1840, 1856 | 16 x 16 | 248 |
| Yard sale, first table | 448, 560 | 264, 304 | 112 x 40 | 40 |
| Yard sale, second table | 464, 568 | 400, 440 | 104 x 40 | 40 |
| White chairs, row | 288, 384 | -1040, -976 | 96 x 64 | 36 |
| White chairs, behind Marguerite's | 672, 768 | 1008, 1072 | 96 x 64 | 36 |
| White chairs, field | -1536, -1440 | -1784, -1720 | 96 x 64 | 36 |
| Swing set | 816, 976 | -1712, -1632 | 160 x 80 | 92 |
| Doghouse | 936, 1000 | -512, -448 | 64 x 64 | 44 |
| Vegetable garden | -800, -608 | -952, -904 | 192 x 48 | 24 |
| Bean rows | -2424, -2320 | -704, -584 | 104 x 120 | 60 |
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
<!-- sizes:end -->

## Where the sizes come from

Sizes follow the [Black Ops 3 scale standards](https://www.3dmappers.com/forum/tutorials-and-helpful-information/1514-black-ops-3-scale-standards). Spawn types follow the [UGX-Mods guide](https://wiki.ugx-mods.com/Modding/Black-Ops-3-Modtools/Mapping/Adding-Zombie-Spawners-Risers-and-Window-Barriers). Both get checked against the stock files once the Mod Tools are installed.

The picture, 3D version, text map and tables are made by `tools/layout.py`, which also tests the layout: every door joins the right two areas, nothing is sealed off, every loop can be run, and every spawn can reach the players. To change something, edit the numbers in that file and run `py tools/layout.py`. Don't edit those parts here by hand.
