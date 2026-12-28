# Building the map, step by step

This covers getting the map into the game so you can play it. Steps marked **You** need the Mod Tools or the game. Steps marked **Claude** happen in this project: just say you're ready.

The first builds were a greybox: the real sizes, doors and zombie spawns as plain blocks. Now the whole park is in, with textures and props.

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

Steam also has an extra pack called **Additional Assets**, with more building pieces from the game's own maps. It's another 98 GB download. The map now uses it, so it has to be installed before you build. To add it, right-click the Mod Tools in your Library, choose **Properties**, then **DLC**, and tick **BOIII Mod Tools - Additional Assets**. Do it when you've finished testing for the day: it takes a while, and Steam usually won't open the Mod Tools until it's done.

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

## 4. Send our map over (Claude)

Close Radiant, then say you're ready. I will:

1. Rebuild the map from the layout and check it (`py tools/greybox.py`).
2. Send the blocks, looks and scripts to the Mod Tools, and make our own signs, colours and 3D models there (`sync.ps1 to-game`). It checks everything first, and sends nothing if a script, model or texture is wrong or a prop stands where zombies walk.
3. If the main map file changed, send that too (`sync.ps1 map-to-game`). I'll always ask first, because Radiant must be closed. This version changes it: that's where the new sun is set.

This version needs the **Additional Assets** pack from step 1. The trees, fridges, bikes and a lot of the junk come from it.

## 5. Look around in Radiant (You)

1. In the Launcher, select the map and press the button with the big **R**, labelled Level Editor.
2. The top left is the 3D view. Hold the right mouse button and drag to turn and to move forwards and back. Hold Ctrl as well to slide up, down and sideways, or Ctrl and Shift to look around. If it moves differently for you, the choices are under **View**, **Camera**, **Camera Movement Mode**.
3. The top right is the same place from above.
4. Hold Shift and click a block to select it. Everything of ours lights up together, because it is one prefab. That way I can rebuild it after your feedback without touching anything you add yourself.
5. Press **N** to show the window with an entity's settings.

Nothing needs changing here yet. Have a look, then close it without saving.

## 6. Play the whole park (You)

Build and copy it as in step 3, or run these two instead of opening the Launcher. Close Radiant first:

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 build
```

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 built-to-game
```

The first build of a new version takes longer, because every new texture and prop has to be converted once. This one has a lot of new ones.

This version changes nearly everything, so it needs the full build: **Compile, Light and Link**. Play it in this order. The first table takes about 15 minutes, and most of what can go wrong will show there.

**Before the power**

| Try this | You should see |
|---|---|
| Look around when you start | The bar deck on your right, under a sign that says LAST ROUND. On your left, a black coupe next to the rusty green car, and a bathtub on wheels on the lawn |
| Look at the light | A lower, warmer sun and long shadows. Far trees a little hazy. Tell me if it's too dark, too orange or too foggy |
| Walk to the lane | A white van and a yellow car nose to nose, with dirt trails worn into the ground around them |
| Go through Door 1 and down the lane | Half a house parked across the road. The way past is around J-Roc's or Phil's, or straight through either one |
| Play two or three rounds here | Zombies climb out of the closed trailers and keep coming. None should stop in a window or doorway |
| Watch zombies near cars and junk | They walk around everything. None should walk through anything taller than your knee |
| Open the gate into the Dump | A garbage mountain taller than the trailers, with one path round it. Run laps and see if they line up behind you |
| Climb the stairs at the back of the Dump | High Rent, a purple trailer standing on crushed cars. You can run in one end and out the other |
| Go west into Low Rent Lane | A pale blue trailer called The Ice Box and a coral one called Suds and Snacks, both open |
| Run down the middle of the rink | You slide. The black mats along both sides grip like normal floor. Juggernog is at the far end |
| Open the field | Six sheds with open doors, a hot tub and a giant can of beans |
| Shoot a paddling pool, then look into it | It splashes, and you can see a printed floor under the water |
| Look at the hockey nets by the entrance road | They face each other |

**With the power on.** It's still behind the Dump, on the far side of the brick pump house.

| Try this | You should see |
|---|---|
| Wait a few seconds after pulling the switch | Two messages: Pack-a-Punch needs a fuse, and Wattie wants four cheeseburgers for it |
| Try either Pack-a-Punch | It says there's no fuse. The perk machines do work |
| Find a cheeseburger | They sit on tables, beds and counters, never two in the same area. [All the hiding places](LAYOUT.md#perks-power-and-the-box) are in the layout |
| Take them to the yellow trailer on Low Rent Lane | Hold the use button at the teal door. After four, sparks, and both Pack-a-Punch machines start |
| Pull a trap switch, 1,000 points | Sparks or flames between the posts. Zombies that walk in die. So can you |
| Buy the time-out in the mattress ring, 2,000 points | The ropes close, nothing can hurt you for 60 seconds, and zombies crowd round outside |
| Ride the lander from the campground, 500 points | It lifts off with fire and smoke, flies over the park and lands by the power. You can't be hurt on the way |
| Try a snack machine, 500 points | Something random: speed, health, grenades, 1,500 points or nothing |

![Six of the new places, in Claude's own preview. The game's lighting will look different](new-places.jpg)

Where the guns are:

| Gun | Type | Cost | Where |
|---|---|---|---|
| KRM-262 | Shotgun | 750 | On the start trailer, past the bar steps, on your right when the game starts |
| Sheiva | Assault rifle | 500 | Turn around, walk to the wide lane and turn left. It's on the end of the second trailer on your right |
| Kuda | SMG | 1250 | Through Door 1, on the end of the first trailer on your right |
| KN-44 | Assault rifle | 1400 | Through Door 1 and down the lane, on the end of the second trailer on your left |
| Vesper | SMG | 1250 | The front gate, on the end of a trailer beside the yellow gate to the field |
| M8A7 | Assault rifle | 1500 | The field, on the back end of the middle trailer |
| VMP | SMG | 1300 | The office yard, on the front of the white trailer with green trim |
| HVK-30 | Assault rifle | 1600 | The docks, on the lilac trailer |

Questions worth answering while you play: is it narrow enough now, and is it too tight anywhere? Is it hard enough? Which loop is best for training? Do any zombies get stuck, and where? Does the lander make a sound? Does anything look wrong, like a purple and black pattern, a floating prop or an error sign? Which area needs more to look at?

## If something goes wrong

| What happens | Try this |
|---|---|
| The build stops with an error | Copy the text from the first line that says `ERROR` and paste it to me. Later errors are often caused by the first |
| The map isn't in the game's list | Run `sync.ps1 built-to-game` again. It has to run after every build |
| You start in empty space, or fall | Tell me, and don't change anything. The blocks file probably isn't where the map expects it |
| Zombies stand still | Note where they are and where you were |
| Something has a purple and black pattern | That texture didn't make it into the build. Tell me what it is on, or send a screenshot |

## What has been checked, and what hasn't

`tools/greybox.py` reads its own file back and walks around in it. It checks that every block is closed and none overlap, that you can reach everywhere in the layout and nowhere else, that shut doors keep you in, that you can't jump out, that every spot is inside a zone, that every spawn is in a sensible place, that you can walk up to every gun and machine, and that the map script joins every door. The looks are checked too: building stops if a door, window, sign or patch overlaps another one on the same wall.

`tools/fit.py` measures the real shape of every prop and stops if one sticks out where zombies walk. It also looks up every model and texture by name. `tools/check_scripts.py` compares every call in our scripts with Treyarch's own.

`tools/test/run.ps1` plays the finished map without the game. A player runs every loop and into every trailer, jumps around at random trying to get out, and trains 24 zombies on every loop. One zombie from every spawn has to reach every area and every trailer.

I've also checked the template, stock pieces, textures and scripts it relies on against your installed Mod Tools. Its windows are named the way Treyarch names them in its own map, The Giant.

Only the game can show the rest: how it looks and sounds, how bright the new sun is, whether real zombies find their way, whether the ice, the traps, the ring, the lander and the burger quest work, and whether it's fun. This version built without errors on 28 December, but nobody has played it yet.
