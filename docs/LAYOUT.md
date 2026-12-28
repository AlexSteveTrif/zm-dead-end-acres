# Layout

So far this covers **Front Gate** and **Trailer Row**, the two areas in the first playable test. The other areas get added later.

![Map of Front Gate and Trailer Row](start-area.svg)

**Walk around it:** open `docs/start-area-3d.html` in Chrome or Edge. It's the same layout in simple 3D shapes. Move with W A S D, sprint with Shift, open Door 1 with F, and let zombies out with Z.

## How to read it

- **Units:** 1 unit = 1 inch in Radiant, the level editor. A player is 72 tall and 32 wide.
- **Scale:** the game's world is built about 20% bigger than real life, because true sizes feel cramped. These trailers are 192 x 768, or 16 x 64 ft in the game.
- **Positions:** X runs west to east, Y runs south to north. X 0, Y 0 is the middle of the front gate.
- **Zone:** an area the game switches on when players can reach it. Zombies only spawn in zones that are on.
- **Ground spawn:** a zombie climbs out of the ground. In the story, these are the thawed patches.
- **Window spawn:** a zombie tears the boards off a window and climbs in. Players can rebuild the boards for points.
- **Loop:** a route that comes back to where it started, so you can run zombies around without getting cornered.

## Text map

Each square is 64 x 64 units. The numbers are the south edge (Y) and west edge (X) of the squares.

<!-- map:start -->
```text
 2112 |~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
 2048 |++++      ########################....R6..........
 1984 |++++      ########################..........................X2
 1920 |++++      ########################......................R5..X2
 1856 |++++..R3........oooooooo....................................X2
 1792 |++++............oooooooo....................................X2
 1728 |++++........////..............................    ########################
 1664 |++++........////........oooooooo..............    ########################
 1600 |++++......MMMMMMMMMMMMMMMMMMMMMMMM    ........    ########################
 1536 |++++R2....MMMMMMMMMMMMMMMMMMMMMMMM    ......................
 1472 |++++......MMMMMMMMMMMMMMMMMMMMMMMM    ..................R4..
 1408 |++++........oooo............////............................
 1344 |++++........oooo............////............................
 1280 |++++..R1..........cccccc......................    ########################
 1216 |++++..............cccccc......................    ########################
 1152 |++++      ########################    ........    ########################
 1088 |++++      ########################    ........
 1024 |++++      ########################    ........
  960 |++++                                  D1D1D1D1
  896 |++++                              cccc............
  832 |++++                  F1          cccc............########################
  768 |++++                              cccc............########################
  704 |++++JJJJJJJJJJJJJJJJJJJJJJJJJJJJJJ................########################
  640 |++++JJJJJJJJJJJJJJJJJJJJJJJJJJJJJJ..........................X1
  576 |F2++JJJJJJJJJJJJJJJJJJJJJJJJJJJJJJ......................F6..X1
  512 |++++JJJJJJ======////........................................X1
  448 |++++JJJJJJ======////P4..P3..P2..P1..........................X1
  384 |++++JJJJJJ======////..............................########################
  320 |++++........////....CCCCCCCCCC............TTTT....########################
  256 |++++........////....CCCCCCCCCC............TTTT....########################
  192 |++++..............................oo......TTTT............cccc
  128 |++++F3............................oo..F4..TTTT........F5..cccc
   64 |++++..............................oo......TTTT............cccc
    0 |------------------------------------GGGGGGGGGGGG--------------------------
    Y +|-------|-------|-------|-------|-------|-------|-------|-------|-------|
    X  -1344   -1088   -832    -576    -320    -64     192     448     704     960
```
<!-- map:end -->

| Mark | Meaning | Mark | Meaning |
|---|---|---|---|
| `..` | Open ground | `P1` to `P4` | Player starts |
| `JJ` | Julian's trailer, open inside | `F1` to `F6` | Front Gate zombie spawns |
| `MM` | Marcel's trailer, open inside | `R1` to `R6` | Trailer Row zombie spawns |
| `##` | Closed trailer | `D1` | Door 1 |
| `==` `//` | Deck and steps | `X1` `X2` | Later exits, blocked for now |
| `CC` | Ricky's car | `GG` `--` | Front gate and fence |
| `TT` | Priya's truck | `++` | Cemetery |
| `cc` `oo` | Snowed-in car, junk | `~~` | Frozen lake |

Blank squares are deep snow that players can't cross.

## The two areas

**Front Gate (`start_zone`).** Players start in Julian's driveway, facing the deck, with Ricky's car on their left. It follows your photo: the trailer's big front window faces the road, the steps lead up to a deck, and the addition is at the back. You can go in through the deck door, through the living room or the addition, and back out. The kitchen end has one way out, so it's a risky place to hold. Two trailers across the road are boarded up.

**Trailer Row (`row_zone`).** Two lanes between trailers, joined by an alley along the cemetery fence. Marcel's trailer sits between them and is a shortcut through the middle. The road opens up at the north end, by the lake.

The gaps between trailers are 1.3 times a trailer's width. In your aerial photo they're about 1.1 to 1.5.

## Doors and exits

| Name | Joins | Blocked by | Cost |
|---|---|---|---|
| Door 1 | Front Gate and Trailer Row | Snowbank, an old couch and shopping carts | 750 |
| Exit 1 | Front Gate and the Laundromat | Plywood for now | Later |
| Exit 2 | Trailer Row and Central Green | Plywood for now | Later |

750 is a starting point. Players should start with 500 points, so they need a few kills before they can open it. We'll adjust it after you've played it.

## Zombie spawns

<!-- spawns:start -->
| Spawn | Area | Type | Where | X, Y |
|---|---|---|---|---|
| F1 | Front Gate | Window | Snowed-in yard behind Julian's, in through the living room window | -608, 856 |
| F2 | Front Gate | Window | Cemetery, in through the addition's window | -1296, 576 |
| F3 | Front Gate | Ground | Gap in the cemetery fence, west end of the lawn | -1168, 128 |
| F4 | Front Gate | Ground | Thawed patch inside the gate | -96, 128 |
| F5 | Front Gate | Ground | Thawed patch in the parking | 400, 144 |
| F6 | Front Gate | Ground | Thawed patch between Lots 2 and 4 | 480, 576 |
| R1 | Trailer Row | Ground | South end of the back alley | -1120, 1280 |
| R2 | Trailer Row | Ground | Gap in the cemetery fence behind Marcel's | -1168, 1568 |
| R3 | Trailer Row | Ground | North end of the back alley | -1120, 1856 |
| R4 | Trailer Row | Ground | Thawed patch between Lots 6 and 8 | 480, 1472 |
| R5 | Trailer Row | Ground | Thawed patch by Exit 2 | 480, 1920 |
| R6 | Trailer Row | Ground | End of the road, by the lake | -96, 2048 |
<!-- spawns:end -->

Front Gate has two window spawns so you get to board up windows right away. Trailer Row has none, because every window there faces a lane players can already walk in.

## Player routes

<!-- routes:start -->
| Route | Where | Length |
|---|---|---|
| A | Around Ricky's car (loop) | 1130 units, about 29 m |
| B | Around Julian's lot (loop) | 2070 units, about 53 m |
| C | Around Marcel's (loop) | 3170 units, about 80 m |
| D | Through Marcel's trailer (shortcut) | 1000 units, about 25 m |
<!-- routes:end -->

The game's guideline is lanes at least 160 wide for fighting, with pinch points down to 96 if they're short. These are the narrowest places:

<!-- lanes:start -->
| Lane | Clear width |
|---|---|
| Driveway, beside Ricky's car | 224 |
| Lawn | 192 |
| Trailer Row road | 256 |
| South lane | 160, with one 128-wide pinch point 128 long |
| North lane | 160 |
| Back alley | 192 |
<!-- lanes:end -->

## Sizes

Trailer floors and the deck are 48 above the ground. That's six steps, each 8 high and 16 deep. Rooms are 112 high inside, walls are 8 thick, and doorways are 64 wide and 96 high.

<!-- sizes:start -->
| What | X from, to | Y from, to | Size | Height |
|---|---|---|---|---|
| Lot 1, Julian's trailer | -1024, -256 | 576, 768 | 768 x 192 | 168 |
| Lot 1, side addition | -1216, -1024 | 384, 768 | 192 x 384 | 168 |
| Lot 2, boarded up | 256, 1024 | 256, 448 | 768 x 192 | 168 |
| Lot 3, closed | -1024, -256 | 1024, 1216 | 768 x 192 | 168 |
| Lot 4, boarded up | 256, 1024 | 704, 896 | 768 x 192 | 168 |
| Lot 5, Marcel's trailer | -1024, -256 | 1472, 1664 | 768 x 192 | 168 |
| Lot 6, closed | 256, 1024 | 1152, 1344 | 768 x 192 | 168 |
| Lot 7, closed | -1024, -256 | 1920, 2112 | 768 x 192 | 168 |
| Lot 8, closed | 256, 1024 | 1600, 1792 | 768 x 192 | 168 |
| Julian's deck | -1024, -832 | 384, 576 | 192 x 192 | 48 |
| Main steps (6) | -832, -736 | 416, 544 | 96 x 128 | 48 |
| Side steps (6) | -960, -832 | 288, 384 | 128 x 96 | 48 |
| Marcel's front steps (6) | -448, -320 | 1376, 1472 | 128 x 96 | 48 |
| Marcel's back steps (6) | -960, -832 | 1664, 1760 | 128 x 96 | 48 |
| Ricky's car | -672, -384 | 256, 352 | 288 x 96 | 64 |
| Priya's truck | 32, 128 | 64, 352 | 96 x 288 | 88 |
| Mailboxes | -256, -224 | 96, 224 | 32 x 128 | 60 |
| Snowed-in car, parking | 544, 640 | 64, 256 | 96 x 192 | 60 |
| Snowed-in car, by the door | -256, -160 | 768, 960 | 96 x 192 | 60 |
| Snowed-in car, south lane | -768, -576 | 1216, 1312 | 192 x 96 | 60 |
| Shed, south lane | -960, -832 | 1344, 1472 | 128 x 128 | 96 |
| Woodpile, north lane | -544, -352 | 1664, 1728 | 192 x 64 | 48 |
| Boat, north lane | -800, -576 | 1824, 1920 | 224 x 96 | 72 |
| Door 1 | -128, 128 | 960, 1024 | 256 x 64 | 96 |
| Exit 1 | 576, 640 | 448, 704 | 64 x 256 | 128 |
| Exit 2 | 576, 640 | 1792, 2048 | 64 x 256 | 128 |
<!-- sizes:end -->

## Spots saved for later

Leave these clear. They get filled in Phase 6 and 7.

| What | Where |
|---|---|
| First mystery box | Julian's addition, since it's his crate |
| Starter wall weapon | Outside wall of Julian's trailer, facing the driveway |
| Revive machine | Julian's deck |
| Second mystery box spot | North end of the road in Trailer Row |
| Perk machine | Gap between Lots 6 and 8 |
| Curling stone | Marcel's trailer |

## Where the sizes come from

Sizes follow the [Black Ops 3 scale standards](https://www.3dmappers.com/forum/tutorials-and-helpful-information/1514-black-ops-3-scale-standards). Spawn types follow the [UGX-Mods guide](https://wiki.ugx-mods.com/Modding/Black-Ops-3-Modtools/Mapping/Adding-Zombie-Spawners-Risers-and-Window-Barriers). Both get checked against the stock files once the Mod Tools are installed.

The picture, 3D version, text map and tables are made by `tools/layout.py`, which also tests the layout. To change something, edit the numbers in that file and run `py tools/layout.py`. Don't edit those parts here by hand.
