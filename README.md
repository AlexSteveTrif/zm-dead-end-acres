# Sunnyvale

A custom Zombies map for **Call of Duty: Black Ops III**, set in a rundown Nova Scotia trailer park on a hot summer day. It's a personal passion project that I design and refine through playtesting, with AI to assist along the way. The map is free, fan-made and inspired by the TV show *Trailer Park Boys*.

**Tools:** Python, PowerShell, GSC and CSC (the game's scripting languages), JavaScript and WebGL, the official Black Ops III Mod Tools, and Claude Code for AI assistance

![Four spots in the park: the bar and gym, the burger RV, the guest shed and the mattress wrestling ring](docs/park.jpg)

![Six newer places: the garbage mountain, the rink, the cat daycare, the Back Forty, half a house across the road, and the driveway](docs/new-places.jpg)

*These are previews drawn outside the game. The lighting looks different when you play.*

> **Status: playable, and in active development.** The whole park is in, with one short quest. The latest version has passed its automatic checks and still needs a long playtest. [See what's new in each version](CHANGELOG.md). There's no ready-made download yet, so for now you build the map yourself with the free Mod Tools. The [install steps](#install-it-step-by-step) cover all of it, and you don't need any mapping experience.

## Contents

- [About the project](#about-the-project)
- [What it is](#what-it-is)
- [The park](#the-park)
- [How to play it](#how-to-play-it)
- [What you need](#what-you-need)
- [Install it, step by step](#install-it-step-by-step)
- [Get a newer version](#get-a-newer-version)
- [Remove it](#remove-it)
- [Look around without the game](#look-around-without-the-game)
- [If something goes wrong](#if-something-goes-wrong)
- [For mappers: how the project works](#for-mappers-how-the-project-works)
- [What's done and what's next](#whats-done-and-whats-next)
- [Version history](CHANGELOG.md)
- [Credits and legal](#credits-and-legal)

## About the project

I wanted to turn an idea I cared about into a level people can play, and to learn how one comes together from the first sketch onwards. This is my first map.

**How I use AI.** I use AI, through Claude Code, to assist with the design and to help write the scripts that generate the map, the 3D models and the signs.

**What I did.** I came up with the concept and set the direction, the design goals and the rules the project follows. I decide what gets built and in what order, play each version in the game, and keep refining the details until it looks and plays the way I want. After one session that reached round 25, I wrote up more than a dozen changes, from paths that felt too open to a hockey net facing the wrong way. All of them are in now.

**What's under the hood**

- **The level is code.** Python scripts hold every size, position and colour, and write the map files: more than 1,400 solid blocks and 10,000 props.
- **Mistakes are caught before the game runs.** Automated checks confirm that every area can be reached, that players can't get out of the map, that every spawn is somewhere sensible, that no prop stands where zombies walk, and that every script call matches the game's own.
- **The art is generated too.** 45 models, including cars, a camper and boats, and the paint and signs that go with them are made from scripts in about a minute.
- **Bots play it first.** They walk every route in the finished map, go into every trailer, try to escape, and train zombies around every loop. It takes about 20 seconds.
- **The build is scripted.** One PowerShell script finds the game, copies files to the right places, and compiles, lights and links the map.

[For mappers](#for-mappers-how-the-project-works) goes into more detail.

## What it is

Sunnyvale plays like a classic round-based Zombies map. You start with a pistol and 500 points, earn more by killing zombies, open up the park door by door, turn on the power and see how long you last.

Someone poured a whole drum of cattle growth formula on a field that used to be a cemetery. It made everything grow.

| | |
|---|---|
| **Players** | Set up for 1 to 4. Solo has been tested, online co-op hasn't yet |
| **Areas** | 10, each with at least two ways out and a loop for training zombies |
| **Doors** | 15, from 750 to 1,250 points |
| **Perks** | Quick Revive, Juggernog, Speed Cola, Double Tap, Stamin-Up, Mule Kick and Deadshot |
| **Pack-a-Punch** | One, and it moves every round. It can be in 3 places, and it starts with the power |
| **Mystery box** | 7 spots. It starts at a random one, two or three doors from the start |
| **Guns on walls** | 8 |
| **Zombie spawns** | 76: 12 windows they climb out of, and 64 patches of ground |
| **Traps** | 6: four electric and two fire |
| **Trailers** | 22. You can go into 11 of them |
| **Dog rounds** | None |

A few things to look for:

- **The Last Round**, a bar and gym on the deck where you start
- **The Grease Trap**, a burger RV in the middle of the entrance lot
- **Catnap Acres**, a cat daycare with an obstacle course you can run: hoops, jumps and a tunnel
- **Mattress Mayhem**, a backyard wrestling ring that you can run around or over. Pay for a time-out there and nothing can touch you for 60 seconds
- **The Ice Box**, a trailer with a hockey rink inside, and goldfish in the ice
- **The garbage mountain**, taller than the trailers, with one path round it
- **The Loo-nar Lander**, an outhouse on rockets that flies across the park
- Old cars, a van, a camper and boats, all modelled for this map

## The park

![Map of the park, with every trailer numbered](docs/trailer-map.png)

| Area | What's there |
|---|---|
| **Julian's** | Where you start. The bar deck, Quick Revive, the first place for the Pack-a-Punch, and three doors out. Two cars have run into each other on the lane |
| **Trailer Row** | The long lane by the lake, blocked by half a house. Three trailers to run through, one of them a recording studio. Double Tap |
| **Front Gate** | The entrance and the burger RV |
| **Catnap Acres** | A cat daycare with an obstacle course, five cat rooms and a giant can of cat food. Stamin-Up |
| **Supervisor's Office** | The office, a hair salon, the wrestling ring and Mule Kick |
| **The Docks** | A quiet shore path. Narrow and risky. Speed Cola |
| **Low Rent Lane** | A hockey rink and a laundromat to run through, and Randy, who turns the power on. Juggernog |
| **The Dump** | The garbage mountain, a trailer up on crushed cars, and a hangout called the Back Forty |
| **Lahey's Still** | Another place for the Pack-a-Punch, and one end of the lander ride |
| **The Campground** | A clearing in the woods with a motorhome to run around. Deadshot, the third place for the Pack-a-Punch, and the other end of the lander ride |

[docs/LAYOUT.md](docs/LAYOUT.md) has every size, door, spawn and route.

## How to play it

**Getting the power on.** There's no switch. Only Randy can do it, and he wants lunch first:

1. Find four different cheeseburgers. Each one is in another area and glows green, and the game tells you which areas to look in.
2. Take them to the yellow trailer with the teal door on Low Rent Lane. You can hand them over one at a time.
3. After the fourth, the power comes on for everything: perks, the Pack-a-Punch, the traps and the lander.

You never need to open more than five doors to do it, and the burgers are somewhere else every game. In co-op they're shared.

**Guns on the walls**

| Gun | Type | Cost | Where |
|---|---|---|---|
| Sheiva | Assault rifle | 500 | Julian's, across the lane |
| KRM-262 | Shotgun | 750 | Julian's, on the front of the start trailer |
| Kuda | SMG | 1,250 | Trailer Row, just past Door 1 |
| Vesper | SMG | 1,250 | Front Gate, by the gate to the field |
| VMP | SMG | 1,300 | Supervisor's Office, on the front of the office |
| KN-44 | Assault rifle | 1,400 | Trailer Row, further down the lane |
| M8A7 | Assault rifle | 1,500 | Catnap Acres |
| HVK-30 | Assault rifle | 1,600 | The Docks |

**Tips**

- Every door in the park is a big yellow gate with its price on it.
- You can shoot out of the start trailer's windows, and no zombies come in through them.
- Small loops, like the one around the car at the start, are for early rounds. Fast zombies cut the corners. Later on, use the bigger ones round the campground, the obstacle course, the mattress ring or the garbage mountain.

## What you need

| | Notes |
|---|---|
| **A Windows PC** | The Mod Tools only run on Windows |
| **Call of Duty: Black Ops III on Steam** | [Steam store page](https://store.steampowered.com/app/311210/). It has to be the Steam version, because the Mod Tools come through Steam |
| **Black Ops III Mod Tools** | Free on Steam if you own the game. About a 25 GB download |
| **BOIII Mod Tools - Additional Assets** | An add-on in the Mod Tools' DLC list on Steam. About a 98 GB download. The map won't look right without it |
| **Python 3** | Free. The project was built with version 3.14 |
| **Git** | Free, and optional. It makes updating easier |
| **Microsoft Edge** | Already part of Windows. It paints the signs and cars, out of sight |
| **Free disk space** | About 140 GB, on top of the game itself |

Most of the time goes on the two big downloads. You can leave those running and come back.

## Install it, step by step

### Words you'll meet

| Word | Meaning |
|---|---|
| Launcher | The Mod Tools window where maps are created and built |
| Radiant | The level editor that comes with the Mod Tools. You don't need to open it |
| Build | Turning the map's source files into something the game can load |
| PowerShell | The Windows app where you type the commands on this page |

### 1. Install the Mod Tools

1. Install Black Ops III from Steam, and start it once to check that it runs.
2. In Steam, open your **Library**. Click the button just above the search bar and tick **Software**.
3. Find **Call of Duty: Black Ops III - Mod Tools** and install it.
4. Right-click it, choose **Properties**, then **DLC**, and tick **BOIII Mod Tools - Additional Assets**.
5. Wait until Steam has finished downloading both.

The Mod Tools can go on any drive.

### 2. Install Python, Git and Blender

Open **PowerShell** from the Start menu and run these one at a time:

```powershell
winget install --id Python.Python.3.14 -e
```

```powershell
winget install --id Git.Git -e
```

```powershell
winget install --id BlenderFoundation.Blender -e
```

You can also get them from [python.org](https://www.python.org/downloads/), [git-scm.com](https://git-scm.com/downloads/win) and [blender.org](https://www.blender.org/download/). Blender is a free 3D program. You never have to open it: the scripts use it to get a few free models ready for the game.

Close PowerShell, open it again, and check that Python is there:

```powershell
py --version
```

It should answer with `Python 3` and some more numbers.

### 3. Download this project

This puts it in your Documents folder:

```powershell
cd ([Environment]::GetFolderPath('MyDocuments'))
```

```powershell
git clone https://github.com/AlexSteveTrif/zm-dead-end-acres.git
```

```powershell
cd zm-dead-end-acres
```

**Without Git:** click the green **Code** button at the top of this page, choose **Download ZIP**, and unzip it. Open the unzipped folder, click the address bar at the top of the window, type `powershell` and press Enter.

Run every command from here on inside this folder.

### 4. Check that it can find the game

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 where
```

This changes nothing. It should show your game folder, your Mod Tools folder, and `not created yet` next to `Your map:`. If the Mod Tools are in the same folder as the game, it says `inside the game folder`, which is fine.

<details>
<summary><b>It can't find the game or the Mod Tools</b></summary>

The script looks for Steam in `C:\Program Files (x86)\Steam`, and finds your other Steam drives from there. If Steam itself is somewhere else, make a text file called `game-path.txt` in the project folder with two lines: the game's folder, then the Mod Tools' folder. For example:

```text
D:\Steam\steamapps\common\Call of Duty Black Ops III
D:\Steam\steamapps\common\Call of Duty Black Ops III 455130
```

If both are the same folder, one line is enough. To find a folder, right-click the game or the Mod Tools in Steam, then choose **Manage** and **Browse local files**.

</details>

### 5. Create an empty map

The Mod Tools have to set up a blank map first. The next step fills it with this one.

1. Start the Mod Tools from Steam. A black window opens first, then the Launcher. The first start can take a few minutes.
2. Click **New** in the top toolbar.
3. Type this name exactly:

   ```text
   zm_dead_end_acres
   ```

4. Next to **Template**, pick **ZM Mod Level**, then press **OK**.
5. Check that `zm_dead_end_acres` is now in the Launcher's list, then close the Launcher.

### 6. Copy this map into the Mod Tools

First the scripts, the park, and its signs, colours and 3D models. The first time takes a few minutes, because it also downloads a few free models (about 25 MB) from [Poly Haven](https://polyhaven.com):

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 to-game
```

Then the main map file. **Don't skip this one**, or you'll build the empty test room from the template:

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 map-to-game
```

Each command ends with a line that starts with `Done:`.

You may notice an `import` command in the script. You don't need it. It was only used once, when the project was started.

### 7. Build the map

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 build
```

It works through four steps, `List`, `Compile`, `Light` and `Link`, and prints `done` after each. The first build takes the longest, because every texture and prop has to be converted once.

<details>
<summary><b>Would you rather use the Launcher?</b></summary>

1. Open the Launcher and select `zm_dead_end_acres`.
2. Tick **Compile**, **Light** and **Link**. Set Compile to **Full**. A low Light setting is fine.
3. Leave **Run** unticked. On new installs it [can't find the game](https://steamcommunity.com/app/455130/discussions/0/796716542888891348/).
4. Press **Build**, and wait for `Linking` and `done` at the bottom.

</details>

### 8. Copy the built map to the game

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 built-to-game
```

If the Mod Tools are inside the game folder, it says there is nothing to do. That's fine.

### 9. Play

1. Start Black Ops III from Steam.
2. Go to **Zombies**, then **Solo Game**.
3. Pick **Dead End Acres** from the map list. That's the map's name in the menu, usually with a version number after it. It may also show up as `zm_dead_end_acres`.

You should start in a driveway, with a long deck and a bar on your right, and a rusty green car on your left.

## Get a newer version

The [version history](CHANGELOG.md) says what's new in each one, and so does the [Releases page](https://github.com/AlexSteveTrif/zm-dead-end-acres/releases).

Close the Launcher and Radiant, open PowerShell in the project folder, and run these in order:

```powershell
git pull
```

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 to-game
```

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 map-to-game
```

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 build
```

```powershell
powershell -ExecutionPolicy Bypass -File sync.ps1 built-to-game
```

If you downloaded the ZIP, download it again instead of running `git pull`.

`to-game` and `map-to-game` replace the Mod Tools' copy of the map with the one from this project. If you've made changes of your own in Radiant, save a copy of them first.

## Remove it

To take the map out of the game, delete this folder. `sync.ps1 where` shows where the game is:

```text
<game folder>\usermaps\zm_dead_end_acres
```

To take it out of the Mod Tools as well, delete these:

```text
<Mod Tools folder>\usermaps\zm_dead_end_acres
<Mod Tools folder>\map_source\zm\zm_dead_end_acres.map
<Mod Tools folder>\map_source\zm\zm_dead_end_acres.map.bak
<Mod Tools folder>\map_source\_prefabs\zm\zm_dead_end_acres
<Mod Tools folder>\texture_assets\zm_dead_end_acres
<Mod Tools folder>\model_export\zm_dead_end_acres
<Mod Tools folder>\source_data\zm_dead_end_acres.gdt
```

If you don't plan to make maps, uninstall the Mod Tools from Steam to get about 130 GB back. If they share a folder with the game, copy the built map somewhere safe first.

## Look around without the game

The project includes a small 3D version of the park that runs in a web browser. You don't need the game or the Mod Tools for it. Download the project (step 3), then open `docs/sunnyvale-3d.html`.

| Key | What it does |
|---|---|
| W A S D, mouse | Move and look around |
| Shift, Space | Sprint and jump |
| F, O | Open the door next to you, or open every door |
| Z | Let zombies out, or put them away. They can't hurt you |
| 1 to 8 | Jump to an area |
| L, R, Esc | Hide the names, go back to the start, pause |

It's an early mock-up for testing the layout, from 27 December 2026. The real map has changed since then and looks a lot better.

## If something goes wrong

| What you see | What to do |
|---|---|
| `Black Ops III was not found` | Make a `game-path.txt` file, as shown in [step 4](#4-check-that-it-can-find-the-game) |
| `The Mod Tools are not installed, or are still downloading` | Wait for Steam to finish. If it has, make a `game-path.txt` file |
| `Create zm_dead_end_acres in the Mod Tools Launcher first` | Do [step 5](#5-create-an-empty-map), and check the spelling of the name |
| `py` is not recognized | Install Python, then close PowerShell and open it again |
| `Microsoft Edge was not found` | Install Edge. The script uses it to paint the signs and cars |
| `Radiant is open` | Save anything you need in Radiant, close it, and run the build again |
| `Already imported` | You ran `import`. Skip it and carry on with `to-game` |
| `The build stopped at ...` | Open `build.log` in the project folder and find the first error. Later ones are often caused by it |
| The map isn't in the game's list | Run `built-to-game` again. It has to run after every build |
| You're in a small, plain test room | Run `map-to-game`, then build again |
| Purple and black patterns, or missing trees and props | Check that **Additional Assets** has finished downloading, then build again |

Still stuck? [Open an issue](https://github.com/AlexSteveTrif/zm-dead-end-acres/issues) and say which step you're on. Paste the first error from `build.log` if there is one, and take your Windows user name out of any folder paths first.

## For mappers: how the project works

Most of this map isn't drawn by hand in Radiant. Python scripts hold every size, position and colour, check that the layout works, and write the map files that Radiant and the compiler read. Changing a number and running a script moves a trailer, along with everything attached to it.

| Path | What it is |
|---|---|
| `sync.ps1` | Copies files between this project and the Mod Tools, and runs the build |
| `tools/layout.py` | Every size and position. Checks the layout and redraws the map in `docs/` |
| `tools/greybox.py`, `tools/mapfile.py` | Turn the layout into real map files, and check them |
| `tools/looks.py`, and `places`, `setpieces`, `grounds`, `homes`, `yards` and `clutter` beside it | How everything looks, from roofs and trees to the junk in each yard |
| `tools/light.py` | The sun, the sky, lamps and light probes, set up the way Treyarch does it |
| `tools/models.py`, `tools/paint.html`, `tools/art.py` | Our own 3D models, the paint and signs on them, and the script that turns both into files the Mod Tools can read |
| `tools/free_models.py` | Downloads a few free models and has Blender make them light enough for the game |
| `tools/library.py` | Where the bootleg movies and thick novels lie around in the trailers |
| `tools/mend.py` | Repairs the holes in our AI-made models, in Blender, before the game gets them |
| `tools/fit.py`, `tools/check_scripts.py` | Find props that stick out where zombies walk, missing models and textures, and script calls the game doesn't have. `to-game` runs both first |
| `tools/trailer_map.py` | Draws the map with the numbered trailers |
| `tools/preview/` | Takes pictures of the map, the models and the effects without starting the game |
| `tools/test/` | Walks every route in the finished map, tries to escape, and trains zombies on the loops |
| `map/zm_dead_end_acres.map` | The main map file |
| `map/prefabs/` | Made by `tools/greybox.py`. Don't edit these by hand |
| `usermap/` | The map's scripts, zone file and sound settings |
| `CHANGELOG.md` | What's new in each version. `build` takes the version number from its top entry |
| `docs/` | The [plan](docs/PLAN.md), [work log](docs/LOG.md), [layout](docs/LAYOUT.md), [story](docs/LORE.md) and [build notes](docs/BUILD.md) |

The scripts only use what comes with Python, so there's nothing else to install.

**To change something:** edit the layout or the looks, then check and redraw the layout:

```powershell
py tools/layout.py
```

Make the map files again. Nothing is written if a check fails:

```powershell
py tools/greybox.py
```

Then run `to-game`, `build` and `built-to-game`, as in the install steps. If you only changed a script in `usermap/`, you can skip the full build, and tick just **Link** in the Launcher.

**To let the bots play the finished map**, which takes about 20 seconds:

```powershell
powershell -ExecutionPolicy Bypass -File tools/test/run.ps1
```

**All the `sync.ps1` commands**

| Command | What it does |
|---|---|
| `where` | Shows the folders it found. Changes nothing |
| `to-game` | Copies scripts and map pieces to the Mod Tools, and makes the art |
| `map-to-game` | Copies the main map file to the Mod Tools, and keeps the old one as a `.bak` |
| `from-game` | Copies the main map file back into this project, after saving in Radiant |
| `build` | Compiles, lights and links the map |
| `built-to-game` | Copies the finished map to the game |
| `save-build` | Keeps a copy of the version you have, in a folder named by version, date and time. After the first one, every new build is kept too, and each needs its own entry in `CHANGELOG.md`. Each takes about 2 GB |
| `builds` | Lists the versions you've kept |
| `load-build 0.4` | Puts a kept version back in the game, by its version or its number in that list |
| `share` | Zips the version in the game into a folder you choose, such as Google Drive, for a friend. Put that folder's full path in a file called `share-path.txt` first. From then on, `built-to-game` does it too |
| `release` | Only for the project's owner. Gives the newest version its own entry on the Releases page |
| `import` | Only for starting a project from scratch |

## What's done and what's next

- [x] The whole park, with doors, zones and zombie spawns
- [x] Power, seven perks, Pack-a-Punch, wall guns and the mystery box
- [x] First full detail pass: textures, roofs, woods, cars, furniture and junk
- [x] First long playtest, up to round 25
- [x] Tighter, busier paths and a harder game
- [x] More trailers you can go into, and a second lane
- [x] Traps, and a ride across the map
- [x] A short quest to turn the power on
- [ ] A long playtest of all of that
- [ ] A bigger quest
- [ ] Sound, and more work on the lighting
- [ ] An online co-op test
- [ ] A Steam Workshop release, so installing takes one click

The full list is in [docs/PLAN.md](docs/PLAN.md). Feedback is welcome. [Open an issue](https://github.com/AlexSteveTrif/zm-dead-end-acres/issues) if you find a bug, a spot where zombies get stuck, or a way out of the map.

## Credits and legal

- Concept, direction and playtesting by [Alex Trif](https://github.com/AlexSteveTrif). AI assisted with the design and code, as described in [About the project](#about-the-project).
- Built with the Black Ops III Mod Tools by Treyarch and Activision. The map script, zone file and main map file started from their **ZM Mod Level** template.
- The garden gnomes, plastic chairs, old TVs, brown sofas and the covered car are free models from [Poly Haven](https://polyhaven.com), which anybody may use for anything (CC0). The scripts that download them are powered by Poly Haven.
- This is an unofficial fan project. It isn't connected to or endorsed by Activision, Treyarch, or the makers of *Trailer Park Boys*. All names and trademarks belong to their owners.
- The project doesn't include the game, its textures, models or sounds, or any video or audio from the show. The stock pieces the map uses come from your own copy of the Mod Tools when you build it.
- There's no open-source licence yet. You're welcome to build the map and play it. Please ask before reusing parts of it in your own project.
