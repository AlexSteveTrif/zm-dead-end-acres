# Layout

The whole park, laid out like a classic Call of Duty zombies map.

![Map of Sunnyvale](sunnyvale-map.svg)

**Walk around it:** open `docs/sunnyvale-3d.html` in Chrome or Edge.

## How to read it

- **Units:** 1 unit = 1 inch in Radiant, the level editor. A player is 72 tall and 32 wide.
- **Scale:** the game's world is built about 20% bigger than real life, because true sizes feel cramped. Trailers are 192 x 768, or 16 x 64 ft in the game.
- **Positions:** X runs west to east, Y runs south to north. X 0, Y 0 is on the lane in front of Julian's trailer.
- **Zone:** an area the game switches on when players can reach it. Zombies only spawn in zones that are on.
- **Ground spawn:** a zombie climbs out of the ground. In the story, these are the patches where the grass is too tall and too green.
- **Window spawn:** a zombie tears the boards off a window and climbs in. Players can rebuild the boards for points.

## Based on the real park

This follows the season 3 Sunnyvale in our aerial photo: one road in, a T-junction, a lane with trailers end-on to it on both sides, a lake down one side and a turnaround at the far end. The real lane is about twice as long. Ours is shortened so nothing is a long, empty run. Bubbles' Field is where the woods are in the photo.

## Built for training zombies

Training means running in a circle so every zombie ends up behind you in one line. For that you need room, something to run around, and a way out. So:

- Every area has at least two ways out once its doors are open. Only the Pack-a-Punch shack has one.
- Every area has its own loop. Two are wide open circles. The rest go around something solid.
- Four long laps link the areas together, so you can keep moving through the whole map.

A test bot ran every loop for 90 seconds with 24 zombies after it, the most the 3D version lets out. In both open circles, it got all 24 into one line and wasn't hit once after the first half minute. The long lake loop and the north and south laps were nearly as good. Loops around small things, like the boats or Ricky's car, are for early rounds, because fast zombies can cut the corner.

<!-- loops:start -->
| Loop | Where | Length | Narrowest spot |
|---|---|---|---|
| 1 | Around Ricky's car. Julian's | 1140 units, about 29 m | 192 |
| 2 | Around Julian's lot. Julian's | 2130 units, about 54 m | 120 |
| 3 | Around Phil Collins'. Trailer Row | 2960 units, about 75 m | 224 |
| 4 | The long lake loop. Trailer Row | 3820 units, about 97 m | 256 |
| 5 | Around J-Roc's. Trailer Row | 3060 units, about 78 m | 192 |
| 6 | Open circle in Bubbles' Field. Bubbles' Field | 2430 units, about 62 m | 992 |
| 7 | Around Bubbles' shed. Bubbles' Field | 2000 units, about 51 m | 256 |
| 8 | Around the Dirty Burger. Front Gate | 2350 units, about 60 m | 240 |
| 9 | Around Barb's flower bed. Supervisor's Office | 2180 units, about 55 m | 224 |
| 10 | Around the boats. The Docks | 1980 units, about 50 m | 224 |
| 11 | Around the junk pile. The Dump | 2380 units, about 61 m | 384 |
| 12 | Open circle at the Dump. The Dump | 2430 units, about 62 m | 1024 |
| 13 | Through J-Roc's studio (a shortcut, not a loop). Trailer Row | 1030 units, about 26 m | 64 |
| N | North lap. Julian's, Front Gate, Supervisor's Office | 3890 units, about 99 m | 144 |
| W | West lap. Julian's, Trailer Row, Bubbles' Field, Front Gate | 5950 units, about 151 m | 144 |
| E | Lake lap. Julian's, Trailer Row, The Docks, Supervisor's Office | 6470 units, about 164 m | 224 |
| S | South lap. Trailer Row, The Dump, Bubbles' Field | 5880 units, about 149 m | 256 |
<!-- loops:end -->

The game's own guideline is at least 160 wide for a lane you fight in, with short pinch points down to 96.

## The areas

**Julian's (`start_zone`).** Players start in the driveway, facing the deck, with Ricky's car on their left. It follows your photo: the big front window faces the lane, the steps go up to a deck, and the addition is at the back. You can go in by the deck and out through the addition. Three doors lead out, all the same price, so the first choice is yours.

**Trailer Row (`row_zone`).** The long lane by the lake. The gaps between the lake-side trailers join the lane to the shore path, so you can loop around one trailer or two. J-Roc's studio is a shortcut through the middle of the west side.

**Front Gate (`gate_zone`).** The entrance, with the Sunnyvale sign and Mr. Lahey's car stuck in the gate. The Dirty Burger truck and its tables sit in the middle of the lot.

**Bubbles' Field (`field_zone`).** The biggest open space, with Bubbles' shed in one corner. The main training spot.

**Supervisor's Office (`office_zone`).** The power switch is inside Mr. Lahey's trailer, which has a door at each end. Lucy and Sarah's salon is across the yard. The lane ends in a turning circle around Barb's flower bed.

**The Docks (`docks_zone`).** The quiet end of the shore. The narrowest loop on the map, and a dock with only one way off.

**The Dump (`dump_zone`).** A wide gravel yard. The west side is open for training. The junk pile and Ray's sleeper cab are at the east end.

**Lahey's Still (`still_zone`).** Pack-a-Punch. One way in and out.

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
| 11 | The Dump and Lahey's Still | Opens with the power |
<!-- doors:end -->

The prices are a starting point. Players should start with 500 points, so a 750 door takes a few kills. We'll adjust them after you've played it.

## Text map

Each square is 128 x 128 units. The numbers are the south edge (Y) and west edge (X) of the squares.

<!-- map:start -->
```text
  2560 |                                                                ~~~~~~~~~~~~
  2432 |                    ................................            ~~~~~~~~~~~~
  2304 |                    ................................            ~~~~~~~~~~~~
  2176 |                    ................oooooooo........            ~~~~~~~~~~~~
  2048 |                    ................oooooooo........            ~~~~~~~~~~~~
  1920 |                    ................................            ~~~~~~~~~~~~
  1792 |                    ................................    ............~~~~~~~~
  1664 |                    ........................############............~~~~~~~~
  1536 |                        LLLLLLLLLLLL........D8##########............~~~~~~~~
  1408 |  ..................10..LLLLLLLLLLLL........D8..............................
  1280 |  ..................10......................D8..............................
  1152 |  ....BBBBBBBB......10......................############....oo......~~~~~~~~
  1024 |  ....BBBBBBBB......    SSSSSSSSSSSS........############....oooo....~~~~~~~~
   896 |  ..................    SSSSSSSSSSSS........      ..........oooo....~~~~~~~~
   768 |  ..................D3..............D2D2D2D2      ..........oo......~~~~~~~~
   640 |  CCCC..............D3......................############............~~~~~~~~
   512 |  ..................D3......................############........~~~~~~~~~~~~
   384 |####..####..####D4D4D3............................      ........~~~~~~~~~~~~
   256 |####  ####  ####....JJJJJJJJJJJJJJJJ..............      D9D9D9D9~~~~~~~~~~~~
   128 |####  ####  ####....JJJJJJJJJJJJJJJJ........############........~~~~~~~~~~~~
     0 |####  ####  ####....JJJJ........P*..........############........~~~~~~~~~~~~
  -128 |####  ####  ####....JJJJ....................      ..............~~~~~~~~~~~~
  -256 |####  ####  ####..............CCCC..........      ..............~~~~~~~~~~~~
  -384 |####..####..####............................############........~~~~~~~~~~~~
  -512 |  ..................    ############D1D1D1D1############........~~~~~~~~~~~~
  -640 |  ..................    ############............................~~~~~~~~~~~~
  -768 |  ....BBBB........D5............................................~~~~~~~~~~~~
  -896 |  ................D5........................############........~~~~~~~~~~~~
 -1024 |  ................D5....RRRRRRRRRRRR........######oooo##........~~~~~~~~~~~~
 -1152 |  ......................RRRRRRRRRRRR............................~~~~~~~~~~~~
 -1280 |  ..............................................................~~~~~~~~~~~~
 -1408 |  ..........................................############........~~~~~~~~~~~~
 -1536 |  ......................############........############........~~~~~~~~~~~~
 -1664 |  ..................    ############............................~~~~~~~~~~~~
 -1792 |  ..................                ............................~~~~~~~~~~~~
 -1920 |        ..D7D7D7....................D6D6D6D6............
 -2048 |        ................................................
 -2176 |        ................................................
 -2304 |        oooooo..............oooooooooo..........................
 -2432 |        oooooo..............oooooooooo......oooooo......11......
 -2560 |        oooooo..............oooooooooo..................11......
 -2688 |        ........................................................
 -2816 |        ................................................
 -2944 |        ................................................
     Y +|-------|-------|-------|-------|-------|-------|-------|-------|-------|
     X  -2560   -2048   -1536   -1024   -512    0       512     1024    1536    2048
```
<!-- map:end -->

| Mark | Meaning | Mark | Meaning |
|---|---|---|---|
| `..` | Open ground | `D1` to `11` | Doors |
| `JJ` | Julian's trailer | `CC` | Ricky's car and Lahey's car |
| `RR` | J-Roc's | `BB` | Bubbles' shed and the Dirty Burger |
| `LL` | Lahey and Randy's, with the power | `oo` | Junk to run around |
| `SS` | Lucy and Sarah's salon | `##` | Closed trailer |
| `P*` | Player start | `~~` | Lake |

Blank squares are off the map: trees, fences and back yards.

## Zombie spawns

<!-- spawns:start -->
| Spawn | Area | Type | Where | X, Y |
|---|---|---|---|---|
| A1 | Julian's | Window | Behind Julian's, in through the living room window | -608, 392 |
| A2 | Julian's | Window | Beside the path, in through the addition's window | -1248, 128 |
| A3 | Julian's | Ground | West end of Julian's lawn | -1144, -312 |
| A4 | Julian's | Ground | Yard across the lane | 384, 384 |
| A5 | Julian's | Ground | Entrance road, by Door 3 | -1144, 768 |
| A6 | Julian's | Ground | In front of Cory and Trevor's | 176, 704 |
| B1 | Trailer Row | Ground | South end of the lane | 176, -1696 |
| B2 | Trailer Row | Ground | Beside Tyrone's | 832, -528 |
| B3 | Trailer Row | Ground | North end of the lake path | 1392, 160 |
| B4 | Trailer Row | Ground | South end of the lake path | 1392, -1696 |
| B5 | Trailer Row | Ground | Behind J-Roc's | -1192, -1392 |
| B6 | Trailer Row | Ground | Yard behind Tyrone's | 736, -96 |
| B7 | Trailer Row | Ground | Beside J-Roc's | -528, -728 |
| C1 | Front Gate | Ground | Beside the Sunnyvale sign | -2320, 896 |
| C2 | Front Gate | Ground | East side of the lot | -1376, 912 |
| C3 | Front Gate | Ground | West side of the lot | -2336, 1248 |
| C4 | Front Gate | Ground | Behind the Dirty Burger | -1808, 1376 |
| C5 | Front Gate | Ground | South side of the entrance road | -1968, 528 |
| D1 | Bubbles' Field | Ground | North-west corner | -2336, -416 |
| D2 | Bubbles' Field | Ground | South-east corner | -1440, -1696 |
| D3 | Bubbles' Field | Ground | South-west corner | -2336, -1696 |
| D4 | Bubbles' Field | Ground | North-east corner | -1440, -480 |
| D5 | Bubbles' Field | Ground | Among Ricky's plants | -1888, -416 |
| D6 | Bubbles' Field | Ground | By the trees | -2336, -1056 |
| D7 | Bubbles' Field | Ground | On the path | -1408, 128 |
| E1 | Supervisor's Office | Ground | Behind the office | -1120, 1760 |
| E2 | Supervisor's Office | Ground | North-west, by the trees | -704, 2336 |
| E3 | Supervisor's Office | Ground | North-east corner | 672, 2336 |
| E4 | Supervisor's Office | Ground | Beside Barb's | 672, 1952 |
| E5 | Supervisor's Office | Ground | Yard, by Door 10 | -1136, 1312 |
| E6 | Supervisor's Office | Ground | South end of the lane | 160, 1008 |
| F1 | The Docks | Ground | South end of the shore | 1440, 416 |
| F2 | The Docks | Ground | Yard behind Marguerite's | 736, 928 |
| F3 | The Docks | Ground | North end of the shore | 1120, 1760 |
| F4 | The Docks | Ground | Water's edge | 1648, 1760 |
| F5 | The Docks | Ground | Between Barb's and Marguerite's | 640, 1440 |
| G1 | The Dump | Ground | North-west corner | -1952, -1952 |
| G2 | The Dump | Ground | South-west corner | -1952, -2784 |
| G3 | The Dump | Ground | North-east corner | 928, -1952 |
| G4 | The Dump | Ground | South-east corner | 928, -2784 |
| G5 | The Dump | Ground | By the old headstones | -416, -2784 |
| G6 | The Dump | Ground | North side, by the barrels | -1312, -1920 |
| G7 | The Dump | Ground | South side | 128, -2784 |
<!-- spawns:end -->

## Perks, power and the box

<!-- items:start -->
| What | Area | X, Y |
|---|---|---|
| Quick Revive | Julian's | -616, 108 |
| Mystery box, first spot | Julian's | -1176, 284 |
| Mystery box spot | Trailer Row | 984, -80 |
| Double Tap | Front Gate | -1304, 1080 |
| Stamin-Up | Bubbles' Field | -2408, -776 |
| Mystery box spot | Bubbles' Field | -1376, -1300 |
| Power switch | Supervisor's Office | -1008, 1568 |
| Mule Kick | Supervisor's Office | 744, 2104 |
| Speed Cola | The Docks | 1048, 1184 |
| Mystery box spot | The Docks | 2208, 1408 |
| Juggernog | The Dump | 1000, -2240 |
| Mystery box spot | The Dump | -1330, -2856 |
| Pack-a-Punch | Lahey's Still | 1424, -2464 |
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

Trailer floors and Julian's deck are 48 above the ground. That's six steps, each 8 high and 16 deep. Rooms are 112 high inside, walls are 8 thick, and doorways are 64 wide and 96 high.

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
| Bubbles' platform | -2176, -1920 | -896, -800 | 256 x 96 | 16 |
| Julian's front steps | -832, -736 | -32, 96 | 96 x 128 | 48 |
| Julian's side steps | -960, -832 | -160, -64 | 128 x 96 | 48 |
| J-Roc's front steps | -448, -320 | -960, -864 | 128 x 96 | 48 |
| J-Roc's back steps | -960, -832 | -1248, -1152 | 128 x 96 | 48 |
| Salon steps, lane end | -448, -320 | 1152, 1248 | 128 x 96 | 48 |
| Salon steps, far end | -960, -832 | 1152, 1248 | 128 x 96 | 48 |
| Office front steps | -704, -576 | 1376, 1472 | 128 x 96 | 48 |
| Office back steps | -960, -832 | 1664, 1760 | 128 x 96 | 48 |
| Ricky's car | -672, -384 | -192, -96 | 288 x 96 | 64 |
| Tyrone's car | 160, 256 | -256, -32 | 96 x 224 | 60 |
| Hockey net, west | -1152, -1104 | 592, 688 | 48 x 96 | 48 |
| Hockey net, east | -448, -400 | 592, 688 | 48 x 96 | 48 |
| Picnic table, yard | 448, 576 | 512, 576 | 128 x 64 | 32 |
| Phil's taxi | 160, 256 | -960, -768 | 96 x 192 | 60 |
| Roc Pile van | -256, -160 | -1152, -960 | 96 x 192 | 84 |
| Picnic table, row | 512, 640 | -512, -448 | 128 x 64 | 32 |
| Boat on a trailer | 640, 864 | -1056, -960 | 224 x 96 | 72 |
| Couch and fridge | 512, 704 | -1792, -1728 | 192 x 64 | 60 |
| Rowboat | 1376, 1472 | -1216, -992 | 96 x 224 | 30 |
| Picnic table, lake | 1344, 1472 | -704, -640 | 128 x 64 | 32 |
| Lumber pile | -896, -704 | -704, -640 | 192 x 64 | 40 |
| Old camper | -640, -416 | -1472, -1376 | 224 x 96 | 96 |
| Tires behind J-Roc's | -1280, -1216 | -1120, -992 | 64 x 128 | 40 |
| Lahey's car | -2432, -2224 | 592, 704 | 208 x 112 | 60 |
| Dirty Burger truck | -2112, -1664 | 1056, 1232 | 448 x 176 | 128 |
| Picnic table, burger left | -2048, -1920 | 960, 1024 | 128 x 64 | 32 |
| Picnic table, burger right | -1856, -1728 | 960, 1024 | 128 x 64 | 32 |
| Grease drums | -1664, -1568 | 1088, 1216 | 96 x 128 | 40 |
| Picnic table, gate east | -1408, -1280 | 1408, 1472 | 128 x 64 | 32 |
| Picnic table, gate west | -2432, -2304 | 1408, 1472 | 128 x 64 | 32 |
| Bubbles' shed | -2176, -1920 | -800, -608 | 256 x 192 | 128 |
| Shopping carts | -1920, -1824 | -800, -672 | 96 x 128 | 40 |
| Barb's flower bed | -224, 224 | 2016, 2304 | 448 x 288 | 24 |
| Barb's car | 160, 256 | 1600, 1792 | 96 x 192 | 60 |
| Boat on the shore | 1248, 1376 | 832, 1216 | 128 x 384 | 60 |
| Second boat | 1376, 1504 | 864, 1184 | 128 x 320 | 60 |
| Scrap cars | -2048, -1728 | -2496, -2240 | 320 x 256 | 110 |
| Junk pile | -704, -128 | -2496, -2240 | 576 x 256 | 150 |
| Ray's sleeper cab | 320, 576 | -2464, -2272 | 256 x 192 | 120 |
<!-- sizes:end -->

## Where the sizes come from

Sizes follow the [Black Ops 3 scale standards](https://www.3dmappers.com/forum/tutorials-and-helpful-information/1514-black-ops-3-scale-standards). Spawn types follow the [UGX-Mods guide](https://wiki.ugx-mods.com/Modding/Black-Ops-3-Modtools/Mapping/Adding-Zombie-Spawners-Risers-and-Window-Barriers). Both get checked against the stock files once the Mod Tools are installed.

The picture, 3D version, text map and tables are made by `tools/layout.py`, which also tests the layout: every door joins the right two areas, nothing is sealed off, every loop can be run, and every spawn can reach the players. To change something, edit the numbers in that file and run `py tools/layout.py`. Don't edit those parts here by hand.
