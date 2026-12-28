# Syncs this project with the Black Ops III Mod Tools and the game.
#   where          show the folders it found, and change nothing
#   import         first time only: copy the new template map into this project
#   from-game      copy the Radiant .map file into this project (run after saving in Radiant)
#   to-game        check, then copy scripts, zone files, generated blocks and our own art to the Mod Tools (run before building)
#   map-to-game    copy the .map file to the Mod Tools (close Radiant first; keeps a .bak)
#   build          the same as the Launcher's Build button: Compile (Full), Light (Low) and Link (close Radiant first)
#   built-to-game  copy the built map to the game, ready to play (run after building)
# Steam may put the Mod Tools in the game's folder or in a folder of their own. This finds either.
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('where', 'import', 'from-game', 'to-game', 'map-to-game', 'build', 'built-to-game')]
    [string]$Action
)
$ErrorActionPreference = 'Stop'
$MapName = 'zm_dead_end_acres'
$Title = 'Dead End Acres'  # what the game's menu calls the map
$Repo = $PSScriptRoot
$Steam = 'C:\Program Files (x86)\Steam'

function Find-App($id) {
    # Steam keeps one small file per app, which names its folder and says if it is fully installed
    $vdf = "$Steam\steamapps\libraryfolders.vdf"
    if (-not (Test-Path -LiteralPath $vdf)) { return }
    foreach ($m in [regex]::Matches((Get-Content -LiteralPath $vdf -Raw), '"path"\s+"([^"]+)"')) {
        $apps = $m.Groups[1].Value.Replace('\\', '\') + '\steamapps'
        if (-not (Test-Path -LiteralPath "$apps\appmanifest_$id.acf")) { continue }
        $info = Get-Content -LiteralPath "$apps\appmanifest_$id.acf" -Raw
        $installed = ($info -match '"StateFlags"\s+"(\d+)"') -and ([int]$Matches[1] -band 4)
        if ($installed -and $info -match '"installdir"\s+"([^"]+)"') { return "$apps\common\$($Matches[1])" }
    }
}

$cfg = "$Repo\game-path.txt"
if (Test-Path -LiteralPath $cfg) {
    # Line 1 is the game folder. Line 2 is the Mod Tools folder, if it is a different one
    $set = @(Get-Content -LiteralPath $cfg | ForEach-Object { $_.Trim().Replace('/', '\').TrimEnd('\') } | Where-Object { $_ })
    foreach ($p in $set) {
        if (-not (Test-Path -LiteralPath $p)) { throw "game-path.txt points to a folder that does not exist: $p" }
    }
    $Game = $set[0]
    $Tools = $set[-1]
}
else {
    $Game = Find-App 311210
    $Tools = Find-App 455130
}
if (-not $Game) { throw 'Black Ops III was not found. Install it, or put its full folder path in game-path.txt.' }

$ToolsUser = "$Tools\usermaps\$MapName"
$ToolsMap = "$Tools\map_source\zm\$MapName.map"
$ToolsBlocks = "$Tools\map_source\_prefabs\zm\$MapName"
$GameUser = "$Game\usermaps\$MapName"
$RepoUser = "$Repo\usermap"
$RepoMap = "$Repo\map\$MapName.map"
$RepoBlocks = "$Repo\map\prefabs"
$RepoArt = "$Repo\tools\art.py"
# Made by the build, so it never moves between the project and the Mod Tools
$BuildOutput = '^(zone|english|sound\\zone|zone_source\\[^\\]+)\\'

function Need($path, $hint) {
    if (-not (Test-Path -LiteralPath $path)) { throw "Missing: $path. $hint" }
}

function Copy-Folder($from, $to, $skip) {
    $from = (Get-Item -LiteralPath $from).FullName
    foreach ($f in Get-ChildItem -LiteralPath $from -Recurse -File -Force) {
        $name = $f.FullName.Substring($from.Length + 1)
        if ($skip -and $name -match $skip) { continue }
        New-Item -ItemType Directory -Force -Path (Split-Path "$to\$name") | Out-Null
        Copy-Item -LiteralPath $f.FullName -Destination "$to\$name" -Force
    }
}

if ($Action -eq 'where') {
    $tell = if (-not $Tools) { 'not installed, or still downloading' } elseif ($Tools -eq $Game) { 'inside the game folder' } else { $Tools }
    $made = if ($Tools -and (Test-Path -LiteralPath $ToolsMap)) { $ToolsMap } else { 'not created yet' }
    Write-Host "Game:      $Game"
    Write-Host "Mod Tools: $tell"
    Write-Host "Your map:  $made"
    return
}

if (-not $Tools) {
    throw 'The Mod Tools are not installed, or are still downloading. In Steam, open your Library, click the filter button, tick Software, and install Black Ops III Mod Tools.'
}
$hintNew = "Create $MapName in the Mod Tools Launcher first."

switch ($Action) {
    'import' {
        if (Test-Path -LiteralPath $RepoUser) { throw 'Already imported. Use from-game or to-game.' }
        Need $ToolsUser $hintNew
        Need $ToolsMap $hintNew
        Copy-Folder $ToolsUser $RepoUser $BuildOutput
        New-Item -ItemType Directory -Force -Path (Split-Path $RepoMap) | Out-Null
        Copy-Item -LiteralPath $ToolsMap -Destination $RepoMap -Force
    }
    'from-game' {
        Need $RepoUser 'Run import first.'
        Need $ToolsMap $hintNew
        Copy-Item -LiteralPath $ToolsMap -Destination $RepoMap -Force
    }
    'to-game' {
        Need $RepoUser 'Run import first.'
        Need $ToolsUser $hintNew
        # Check first, so nothing broken is sent
        & py "$Repo\tools\check_scripts.py" $Tools
        if ($LASTEXITCODE) { throw 'A script asks for something the game does not have, so nothing was sent. The message above says where.' }
        & py "$Repo\tools\fit.py" $Tools
        if ($LASTEXITCODE) { throw 'Zombies could walk through the things listed above, so nothing was sent.' }
        Copy-Folder $RepoUser $ToolsUser $BuildOutput
        if (Test-Path -LiteralPath $RepoBlocks) { Copy-Folder $RepoBlocks $ToolsBlocks }
        if (Test-Path -LiteralPath $RepoArt) {
            # Our colours, signs and 3D models are made here, from the Mod Tools' own settings. The first time takes
            # about a minute. After that only what changed is made again. They go in folders of their own beside Treyarch's
            & py $RepoArt $Tools
            if ($LASTEXITCODE) { throw 'Our art could not be made. The message above says why.' }
        }
    }
    'map-to-game' {
        Need $RepoMap 'Run import first.'
        Need $ToolsMap $hintNew
        Copy-Item -LiteralPath $ToolsMap -Destination "$ToolsMap.bak" -Force
        Copy-Item -LiteralPath $RepoMap -Destination $ToolsMap -Force
    }
    'build' {
        Need $ToolsMap $hintNew
        if (Get-Process radiant_modtools -ErrorAction SilentlyContinue) { throw 'Radiant is open. Save your work, close it, and run this again.' }
        $env:TA_GAME_PATH = "$Tools\"
        $env:TA_TOOLS_PATH = "$Tools\"
        $env:TA_LOCAL_ASSET_CACHE = "$Tools\share\assetconvert\"
        $log = "$Repo\build.log"
        Set-Content -LiteralPath $log -Encoding utf8 -Value "Build started $(Get-Date)"
        $steps = @(
            @('List  ', 'gdtdb\gdtdb.exe', '/update'),
            @('Compile', 'bin\cod2map64.exe', '-platform', 'pc', '-navmesh', '-navvolume', '-loadFrom', $ToolsMap, "$Tools\share\raw\maps\zm\$MapName.d3dbsp"),
            @('Light ', 'bin\radiant_modtools.exe', '-ledSilent', '+low', '+localprobes', '+forceclean', '+recompute', $ToolsMap),
            @('Link  ', 'bin\linker_modtools.exe', '-language', 'english', '-modsource', $MapName))
        foreach ($s in $steps) {
            # Each tool looks for its settings beside itself, so it has to start in its own folder
            $exe = "$Tools\$($s[1])"
            $with = $s[2..($s.Count - 1)] | ForEach-Object { if ($_ -match ' ') { "`"$_`"" } else { $_ } }
            $clock = [Diagnostics.Stopwatch]::StartNew()
            $p = Start-Process -FilePath $exe -ArgumentList $with -WorkingDirectory (Split-Path $exe) -NoNewWindow -PassThru -RedirectStandardOutput "$log.part" -RedirectStandardError "$log.err"
            $null = $p.Handle  # without this, PowerShell forgets the exit code
            $p.WaitForExit()
            $said = @(Get-Content -LiteralPath "$log.part", "$log.err" -ErrorAction SilentlyContinue)
            Add-Content -LiteralPath $log -Encoding utf8 -Value (@('', "=== $($s[0].Trim())") + $said)
            Remove-Item -LiteralPath "$log.part", "$log.err" -ErrorAction SilentlyContinue
            $failed = $p.ExitCode
            if ($s[0] -eq 'Link  ') {
                # Link ends with a harmless complaint when the folder has spaces in its name. What counts is whether it made the map
                $made = Get-Item -LiteralPath "$ToolsUser\zone\$MapName.ff" -ErrorAction SilentlyContinue
                $failed = -not ($made -and $made.LastWriteTime -gt (Get-Date).Subtract($clock.Elapsed))
            }
            Write-Host ('{0}  {1,4:N0} s  {2}' -f $s[0], $clock.Elapsed.TotalSeconds, $(if ($failed) { "stopped with code $($p.ExitCode)" } else { 'done' }))
            $said | Where-Object { $_ -match '^\^1' } | Select-Object -Unique -First 8 | ForEach-Object { Write-Host "    $_" }
            if ($failed) {
                $said | Where-Object { $_ -match 'error' } | Select-Object -First 5 | ForEach-Object { Write-Host "    $_" }
                throw "The build stopped at $($s[0].Trim()). Everything it said is in build.log."
            }
        }
    }
    'built-to-game' {
        if ($Tools -eq $Game) {
            Write-Host 'Nothing to do: the Mod Tools are inside the game folder, so the game already sees your map.'
            return
        }
        Need $ToolsUser $hintNew
        if (-not (Get-ChildItem -Path "$ToolsUser\zone\*.ff" -ErrorAction SilentlyContinue)) {
            throw 'The map has not been built yet. In the Mod Tools Launcher, select it and press Build.'
        }
        Copy-Folder $ToolsUser $GameUser
        # The game's menu reads this file. It is only made once, so you can edit it
        if (-not (Test-Path -LiteralPath "$GameUser\usermap.info")) {
            Set-Content -LiteralPath "$GameUser\usermap.info" -Encoding ascii -Value @(
                "mapName `"$MapName`"", "title `"$Title`"", 'description "A trailer park on a hot summer day."',
                'isZombieMap 1', 'maxPlayers 4', 'isModMap 0')
        }
        Write-Host "Copied to $GameUser"
    }
}
Write-Host "Done: $Action (Mod Tools folder: $Tools)"
