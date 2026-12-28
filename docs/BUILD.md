# Building the map, step by step

This covers Phase 5: getting the first area into the game so you can walk around it. Steps marked **You** need the Mod Tools or the game. Steps marked **Claude** happen in this project: just say you're ready.

![The first test area as plain blocks](blocks.png)

This is what you're building first. Mappers call it a greybox: the real sizes, doors and zombie spawns, with none of the looks yet. You test how it plays before anyone spends time making it pretty. Grey is walls. Tan is ground and doors.

## Words you'll meet

| Word | Meaning |
|---|---|
| Launcher | The Mod Tools window where you create, build and publish maps |
| Radiant | The level editor. The Launcher opens it |
| Brush | A plain block. Walls, floors and steps are all brushes |
| Entity | Something that does a job, such as a spawn point, a door trigger or a light |
| Prefab | A saved group of blocks and entities, placed in a map as one piece |
| Zone | An invisible box that tells the game "players may be here". Outside every zone, you die after a few seconds |
| Compile | Turns the blocks into something the game can load. Also works out where zombies can walk |
| Light | Works out the sunlight and shadows |
| Link | Packs everything into the final map files |

## 1. Install the Mod Tools (You)

1. In Steam, open your Library and click the button above the search bar. Tick **Software**.
2. Find **Call of Duty: Black Ops III – Mod Tools** and install it to `H:`. It's a 25 GB download and takes up about 28 GB.
3. When it has finished, check that this project can find it:

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 where
```

You should see a folder, or "inside the game folder", next to `Mod Tools:`.

Steam also has an extra pack called **Additional Assets**, with more building pieces from the game's own maps. It's another 98 GB download. The first tests shouldn't need it, but it should help when we add detail in Phase 8. To add it, right-click the Mod Tools in your Library, choose **Properties**, then **DLC**, and tick **BOIII Mod Tools - Additional Assets**. Do it when you've finished testing for the day: it takes a while, and Steam usually won't open the Mod Tools until it's done.

## 2. Create the map (You)

1. Start the Mod Tools from Steam. A black window opens first, then the Launcher. The first start or first build also has to make a list of everything in the tools, so give it a few minutes if it seems busy.
2. Click **New** in the top toolbar. A window called **New Map or Mod** opens.
3. Type the name exactly: `zm_dead_end_acres`
4. Next to **Template**, pick **ZM Mod Level**, then press **OK**.
5. Check that `zm_dead_end_acres` is now in the Launcher's list of maps.

## 3. Test 1: play the template unchanged (You)

This proves the tools work on your PC before any of our work is involved.

1. In the Launcher, select `zm_dead_end_acres`.
2. Tick **Compile**, **Light** and **Link**. Set Compile to **Full**. A low Light setting is fine for testing. Leave **Run** unticked: on new installs it [can't find the game](https://steamcommunity.com/app/455130/discussions/0/796716542888891348/), so you start the game yourself in step 5.
3. Press **Build** and wait. The text at the bottom ends with `Linking` and `done`.
4. Copy the built map to the game. If the Mod Tools are inside the game folder, this just says there is nothing to do:

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 built-to-game
```

5. Start Black Ops III, go to Zombies, then Solo Game, and pick **Dead End Acres**.

What to look for:

- The map loads and you can move, shoot and buy things.
- Zombies climb in through the boarded-up window. Ours are built the same way, so tell me if they don't.
- Stop by round 4. The template has dog rounds switched on but no dogs in it, so its first dog round never ends. Our version switches them off.

## 4. Swap in our blocks (Claude)

Close Radiant, then tell me the template worked. I will:

1. Copy the new map into this project and commit it (`sync.ps1 import`).
2. Clear out the template's test room, build a bigger sky, and place our blocks (`py tools/greybox.py setup`).
3. Add the script lines at the bottom of this page.
4. Send it all to the Mod Tools (`sync.ps1 to-game` and `map-to-game`).

## 5. Look around in Radiant (You)

1. In the Launcher, select the map and press the button with the big **R**, labelled Level Editor.
2. The top left is the 3D view. Hold the right mouse button and drag to turn and to move forwards and back. Hold Ctrl as well to slide up, down and sideways, or Ctrl and Shift to look around. If it moves differently for you, the choices are under **View**, **Camera**, **Camera Movement Mode**.
3. The top right is the same place from above.
4. Hold Shift and click a block to select it. All our blocks light up together, because they are one prefab. That way I can rebuild them after your feedback without touching anything you add yourself.
5. Press **N** to show the window with an entity's settings.

Nothing needs changing here yet. Have a look, then close it without saving.

## 6. Tests 2 to 5: play our version (You)

Build and copy it exactly as in step 3. Then:

| Test | Do this | You should see |
|---|---|---|
| 2 | Walk around the start trailer, its deck and the car. Go in through both doors | It feels the right size. You can get everywhere, and never fall out |
| 2 | Stand still in a few corners, inside and out, for ten seconds each | Nothing happens. If you die, note where you were |
| 3 | Play a round | Zombies climb out of the ground in the yard and the road, and come through two windows |
| 3 | Buy a gun from a wall. White outlines show where they are | A prompt with the price. Press the use key: the points come off and you're holding it |
| 4 | Get 750 points. From where you start, turn around, walk to the wide lane and turn right. Door 1 is the tan wall at the end | A prompt with the price. Press the use key: the wall goes and the points come off |
| 5 | Go through and play another round | Zombies come up on the far side too, and follow you both ways through the gap |

Where the guns are:

| Gun | Type | Cost | Where |
|---|---|---|---|
| KRM-262 | Shotgun | 750 | On the start trailer, on your right when the game starts |
| Sheiva | Assault rifle | 500 | Turn around, walk to the wide lane and turn left. It's on the end of the second trailer on your right |
| Kuda | SMG | 1250 | Through Door 1, on the end of the first trailer on your right |
| KN-44 | Assault rifle | 1400 | Through Door 1 and down the lane, on the end of the second trailer on your left |

The Vesper, VMP, M8A7 and HVK-30 come with the later areas. The full list is in [LAYOUT.md](LAYOUT.md).

There are five other tan walls: two in the start area and three past Door 1. Those are doors for later, and they don't open yet.

Questions worth answering while you play: is the lane wide enough to run a line of zombies? Is anything too cramped, or too empty? Does the trailer feel too big or too small?

## If something goes wrong

| What happens | Try this |
|---|---|
| The build stops with an error | Copy the text from the first line that says `ERROR` and paste it to me. Later errors are often caused by the first |
| The map isn't in the game's list | Run `sync.ps1 built-to-game` again. It has to run after every build |
| You start in empty space, or fall | Tell me, and don't change anything. The blocks file probably isn't where the map expects it |
| Zombies stand still | Note where they are and where you were |

## The script lines

These go in `usermap/scripts/zm/zm_dead_end_acres.gsc`. I've checked both against the scripts in your own Mod Tools.

At the top of `main()`, before `zm_usermap::main();`:

```c
// The template has no dogs in it, so its first dog round would never end
level.dog_rounds_allowed = false;
```

At the end of `usermap_test_zone_init()`:

```c
// Buying Door 1 lets zombies use the lane beyond it
zm_zonemgr::add_adjacent_zone( "start_zone", "row_zone", "door_1_open" );
```

Neither the script nor the zone file needs a new entry, because both lines go in a file that is already listed.

## What has been checked, and what hasn't

`tools/greybox.py` reads its own file back and walks around in it. It checks that every block is closed and none overlap, that you can reach everywhere in the layout and nowhere else, that you can't jump out, that every spot is inside a zone, and that every spawn is in a sensible place.

I've also checked the template, stock pieces, textures and scripts it relies on against your installed Mod Tools. Its windows are named the way Treyarch names them in its own map, The Giant.

Only the game can show the rest: how it looks, whether zombies find their way, and whether it's fun.
