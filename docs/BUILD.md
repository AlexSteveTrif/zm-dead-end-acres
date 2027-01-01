# Building the map

This guide takes you from a fresh Windows PC to playing the map, then shows you how to look around in the level editor, change things and test your changes. You don't need any mapping experience.

If you only want to install and play, the [README](../README.md#install-it-step-by-step) has a shorter version of steps 1 to 6.

- [Words you'll meet](#words-youll-meet)
- [1. Get everything ready](#1-get-everything-ready)
- [2. Create an empty map](#2-create-an-empty-map)
- [3. Test your setup (optional)](#3-test-your-setup-optional)
- [4. Copy the map into the Mod Tools](#4-copy-the-map-into-the-mod-tools)
- [5. Build it](#5-build-it)
- [6. Play it](#6-play-it)
- [Known problems in this version](#known-problems-in-this-version)
- [What to try first](#what-to-try-first)
- [Look around in Radiant](#look-around-in-radiant)
- [Change the map](#change-the-map)
- [If something goes wrong](#if-something-goes-wrong)
- [What gets checked, and what doesn't](#what-gets-checked-and-what-doesnt)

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

## 1. Get everything ready

You need Black Ops III on Steam, about 140 GB of free space, and these:

| What | Where to get it |
|---|---|
| **Black Ops III Mod Tools** | In your Steam Library, click the button above the search bar, tick **Software**, and install **Call of Duty: Black Ops III - Mod Tools**. About a 25 GB download |
| **Additional Assets** | Right-click the Mod Tools in your Library, choose **Properties**, then **DLC**, and tick **BOIII Mod Tools - Additional Assets**. About a 98 GB download |
| **Python 3** | [python.org](https://www.python.org/downloads/). The project was built with version 3.14 |
| **Blender** | [blender.org](https://www.blender.org/download/). Free. The scripts use it to get a few free models ready, so you never have to open it. The project was built with version 5.3 |
| **Git** (optional) | [git-scm.com](https://git-scm.com/downloads/win). It makes updating easier |

Don't skip Additional Assets. The trees, fridges, bikes and a lot of the junk come from it. Steam may not open the Mod Tools until it has finished downloading, so it's a good one to leave running overnight.

Download the project and go into its folder:

```powershell
git clone https://github.com/AlexSteveTrif/zm-dead-end-acres.git
```

```powershell
cd zm-dead-end-acres
```

Without Git, use **Code**, then **Download ZIP** on the project's GitHub page, unzip it, and open PowerShell in that folder.

Run every command in this guide from the project folder. Start with this one, which changes nothing and shows whether the project can find the game:

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 where
```

| Line | What it should say |
|---|---|
| `Game:` | Your Black Ops III folder |
| `Mod Tools:` | A folder of their own, or `inside the game folder`. Steam does it either way |
| `Your map:` | `not created yet`, until you've done step 2 |

If it can't find one of them, make a text file called `game-path.txt` in the project folder. Put the game's folder on the first line and the Mod Tools' folder on the second. If they share a folder, one line is enough.

## 2. Create an empty map

The Mod Tools have to set up a blank map first. Step 4 fills it.

1. Start the Mod Tools from Steam. A black window opens first, then the Launcher. The first start makes a list of everything in the tools, so give it a few minutes.
2. Click **New** in the top toolbar. A window called **New Map or Mod** opens.
3. Type the name exactly: `zm_dead_end_acres`
4. Next to **Template**, pick **ZM Mod Level**, then press **OK**.
5. Check that `zm_dead_end_acres` is now in the Launcher's list of maps.

## 3. Test your setup (optional)

You can build and play the empty template before adding anything. If something breaks later, you'll know your tools weren't the cause.

1. In the Launcher, select `zm_dead_end_acres`.
2. Tick **Compile**, **Light** and **Link**. Set Compile to **Full**. A low Light setting is fine. Leave **Run** unticked, because on new installs it [can't find the game](https://steamcommunity.com/app/455130/discussions/0/796716542888891348/).
3. Press **Build** and wait. The text at the bottom ends with `Linking` and `done`.
4. Copy the result to the game:

   ```powershell
   powershell -ExecutionPolicy Bypass -File sync.ps1 built-to-game
   ```

5. Start Black Ops III, go to **Zombies**, then **Solo Game**, and pick **Dead End Acres**.

You should be in a small test room where you can move, shoot and buy things. Stop by round 4: the template has dog rounds switched on but no dogs in it, so its first dog round never ends. The real map has them switched off.

## 4. Copy the map into the Mod Tools

Close Radiant first if it's open. Then send the scripts, the park and its art:

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 to-game
```

The first time takes a few minutes. Before it copies anything, it checks every script, model and texture against your Mod Tools, and sends nothing if one is missing. Then it makes the map's own signs, colours and 3D models, using Microsoft Edge out of sight to paint them.

Next, send the main map file, which places everything and sets the sun:

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 map-to-game
```

**You need both.** Without the second one, you'll build the template's test room. Each ends with a line that starts with `Done:`.

You don't need the `import` command. It was only used once, to start the project.

## 5. Build it

Close Radiant, then run:

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 build
```

It does the same as the Launcher's **Build** button, in four steps: `List`, `Compile`, `Light` and `Link`. Each prints how long it took and `done`. The first build takes the longest, because every texture and prop has to be converted once.

You can use the Launcher instead, with the settings from step 3.

Then copy the finished map to the game. Do this after every build:

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 built-to-game
```

If the Mod Tools are inside the game folder, it says there is nothing to do.

**Keeping old versions (optional).** This keeps a copy of the version you have now, in a folder named by version, date and time on the same drive as the game:

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 save-build
```

From then on, every build is kept as soon as it's done. Each one takes about 2 GB, so delete the folders you don't need. If you change the map yourself, add your version at the top of [`CHANGELOG.md`](../CHANGELOG.md) before you build, because every kept build needs its own number. To see them, and to put one back in the game:

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 builds
```

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 load-build 0.4
```

**Sharing it with a friend (optional).** Make a file called `share-path.txt` in this project's folder, with one line in it: the full path of a folder that uploads by itself, such as one in Google Drive. From then on, `built-to-game` also puts `Sunnyvale.zip` there, with a note that says which version it is and how to install it. Each new version replaces the last one. To do only that part:

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 share
```

Close Black Ops III before you copy or load a version. It keeps the map's files open while it runs.

## 6. Play it

1. Start Black Ops III from Steam.
2. Go to **Zombies**, then **Solo Game**.
3. Pick **Dead End Acres**, usually with a version number after it. It may also show up as `zm_dead_end_acres`.

You start in a driveway, with a long deck and a bar on your right. The README has [the way to the power, the guns on the walls and some tips](../README.md#how-to-play-it).

## Known problems in this version

The bugs from the last playtest are fixed: the cheeseburgers that couldn't be picked up, the gates you could only buy from one side, the invisible burger RV and the blocked room. The fixes have passed every automatic check, but nobody has played this version for long yet. If one of those still happens, or you find something new, please [open an issue](https://github.com/AlexSteveTrif/zm-dead-end-acres/issues).

## What to try first

This covers most of the map in about 15 minutes, and it's a good way to check that your build worked.

**Before the power**

| Try this | You should see |
|---|---|
| Look around when you start | A bar deck under a sign that says LAST ROUND. Two old cars and a bathtub on wheels on your left |
| Look into the distance | A low, warm sun, long shadows, and a light haze over the far trees |
| Look at a gate from both sides | Its price on a board in the middle. You can buy it from either side |
| Read the signs as you go | Every one is whole: not cut off, not doubled, and nothing in front of it |
| Wait a few seconds into the first round | A message that the power is out, and the four areas that have a cheeseburger in them |
| Walk to the lane | A white van and a yellow car nose to nose, with dirt trails worn around them |
| Go through Door 1 and down the lane | Half a house parked across the road. Go round it, or through the trailers beside it |
| Play a few rounds | Zombies climb out of closed trailers and out of the ground, and walk around cars and junk instead of through them |
| Open the gate into the Dump | A garbage mountain taller than the trailers, with one path round it |
| Climb the stairs at the back of the Dump | A purple trailer standing on crushed cars. You can run in one end and out the other |
| Go west into Low Rent Lane | A hockey rink inside a trailer, with rounded corners. All of the ice is slippery, and the black mats aren't |
| Open Catnap Acres | A cat daycare with an obstacle course. You can run through the tunnel and the hoops, and over the poles, without stopping |
| Shoot a paddling pool | It splashes |

**Getting the power on**

| Try this | You should see |
|---|---|
| Find a cheeseburger. They glow green | "Hold to take" and which one it is. Hold the use button and it's yours |
| Take one or more to the yellow trailer with the teal door on Low Rent Lane | "Hold to give Randy" and how many you have |
| Hand over the fourth | Sparks, and the power comes on |

**With the power on**

| Try this | You should see |
|---|---|
| Buy a perk, or use the Pack-a-Punch | They work now |
| Look for the Pack-a-Punch when a new round begins | It's gone from where it was. It's in Julian's, by the camp kitchen in the campground, or at Lahey's still, and never in the same place two rounds in a row |
| Pull a trap switch, 1,000 points | Sparks or flames between the posts. Zombies that walk in die, and so can you |
| Buy the time-out in the mattress ring, 2,000 points | The ropes close, and nothing can hurt you for 60 seconds |
| Ride the lander from the campground, 500 points | It lifts off on brown flames, flies over the park and lands by the old pump house |
| Try a snack machine, 500 points | Something random: speed, health, grenades, 1,500 points or nothing |

![Six places in the park: the garbage mountain, the rink, the cat daycare, a backyard bar, half a house across the road, and the driveway](new-places.jpg)

*These are previews drawn outside the game. The lighting looks different when you play.*

## Look around in Radiant

You don't need Radiant to build or play the map, but it's a good way to see how it's put together.

1. In the Launcher, select the map and press the button with the big **R**, labelled Level Editor.
2. The top left is the 3D view. Hold the right mouse button and drag to turn and to move forwards and back. Hold Ctrl as well to slide up, down and sideways, or Ctrl and Shift to look around. If it moves differently for you, look under **View**, **Camera**, **Camera Movement Mode**.
3. The top right is the same place from above.
4. Hold Shift and click a block to select it. The whole park lights up together, because it's one prefab.
5. Press **N** to show the settings of whatever you've selected.

Close it without saving when you're done.

## Change the map

The park is generated. `blocks.map` and `looks.map` in `map/prefabs/` are written by Python scripts, so edit the scripts and not those two files. Anything you change in them by hand is lost the next time the scripts run.

| To change | Edit |
|---|---|
| Where things are, doors, prices, spawns, perks and guns | `tools/layout.py` |
| Textures, colours, roofs, fences and trees | `tools/looks.py` |
| The sun, the sky, contrast, haze, lamps and light probes | `tools/light.py` |
| The big set pieces and the junk in the yards | `tools/places.py`, `tools/setpieces.py`, `tools/grounds.py`, `tools/homes.py`, `tools/catnap.py`, `tools/yards.py` and `tools/clutter.py` |
| Our own 3D models, the paint and signs, and the lander's flames | `tools/models.py`, `tools/paint.html` and `tools/effects.py` |
| The free models: which ones, their size and how light they are | `tools/free_models.py`. Run `py tools/free_models.py again` after a change |
| Where the movies and novels lie, and the hiding places of the secret quest | `tools/library.py`. To see a book in every hiding place: `NOVELS=1 py tools/greybox.py`, and run it again without `NOVELS=1` afterwards. `py tools/preview/hiding.py` checks them all, and `find` after it looks for new ones |
| The secret quest itself, and what the Ray Gun costs | `usermap/scripts/zm/dea_novels.gsc` |
| A Higgsfield model with holes in it | `tools/mend.py`. Its first lines say how to run it |
| How the game behaves | The scripts in `usermap/scripts/zm/` |

After an edit:

1. Check the layout and redraw the map in `docs/`:

   ```powershell
   py tools/layout.py
   ```

2. Write the map files. This takes under a minute, and writes nothing if a check fails:

   ```powershell
   py tools/greybox.py
   ```

3. If you changed the layout, let the test bots play it. This takes about 20 seconds and should end with `All good.`:

   ```powershell
   powershell -ExecutionPolicy Bypass -File tools/test/run.ps1
   ```

4. Run `to-game`, build, and run `built-to-game`, as in steps 4 and 5. You only need `map-to-game` again if `map/zm_dead_end_acres.map` changed.

**Which build you need**

| What you changed | Build |
|---|---|
| Only scripts | Just **Link**, in the Launcher |
| Anything you can see or bump into | The full build: **Compile**, **Light** and **Link** |

**A new script or asset** also needs a line in `usermap/zone_source/zm_dead_end_acres.zone`, which lists what gets packed into the map. `to-game` tells you if a script needs something that isn't there.

**If you add things in Radiant,** put them in the main map and not in the prefab. Then copy the main map back into the project after saving:

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 from-game
```

Rebuilding the park never touches what's in the main map, but `map-to-game` replaces it with the project's copy. It keeps the one it replaced as `zm_dead_end_acres.map.bak`, next to the original.

## If something goes wrong

| What happens | Try this |
|---|---|
| `to-game` says nothing was sent | Read the lines above it. If it lists models or textures that the Mod Tools don't have, check that Additional Assets has finished downloading |
| The build stops with an error | Open `build.log` in the project folder and find the first error. Later ones are often caused by it |
| The map isn't in the game's list | Run `built-to-game` again. It has to run after every build |
| You're in a small test room | Run `map-to-game`, then build again |
| You start in empty space, or fall | The park is missing from the build. Run `to-game`, then build again |
| Something has a purple and black pattern | That texture didn't make it into the build. Check Additional Assets, then build again |
| Zombies stand still or get stuck | That's probably a bug in the map. Please report it |

The README covers [more error messages](../README.md#if-something-goes-wrong).

**To report a problem,** [open an issue](https://github.com/AlexSteveTrif/zm-dead-end-acres/issues). Say where you were, what you expected and what happened. A screenshot helps, and so does the first error from `build.log`. Take your Windows user name out of any folder paths first.

## What gets checked, and what doesn't

| Check | What it makes sure of |
|---|---|
| `tools/greybox.py` | Every block is closed and none overlap. You can reach every area and nowhere else. Shut doors keep you in, and you can't jump out. Every spot is inside a zone, every spawn is somewhere sensible, and the map script joins up every door. No door, window or sign overlaps another on the same wall. Every sign shows its whole picture, and no block stands in front of it |
| `tools/fit.py` | No prop sticks out where zombies walk, every model and texture exists, and none of our own models has a wall you can see through. It measures the real shape of each one |
| `tools/check_scripts.py` | Every call in the scripts matches the game's own scripts, and everything they ask for is packed with the map |
| `tools/test/run.ps1` | Test bots run every loop, walk every trailer from end to end and through every doorway, and try to escape. They train 24 zombies on every loop, and one zombie from every spawn has to reach every area. It also runs `tools/test/camping.py`, which looks for places where you could sit still and have nearly every zombie in one view |

`to-game` runs the second and third for you.

Only playing the map shows the rest: how it looks and sounds, how real zombies move through it, whether everything you can use works, and whether it's fun. The [known problems](#known-problems-in-this-version) above all passed the automatic checks and were found by playing. Online co-op hasn't been tested yet.
