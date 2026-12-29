# Syncs this project with the Black Ops III Mod Tools and the game.
#   where          show the folders it found, and change nothing
#   import         first time only: copy the new template map into this project
#   from-game      copy the Radiant .map file into this project (run after saving in Radiant)
#   to-game        check, then copy scripts, zone files, generated blocks and our own art to the Mod Tools (run before building)
#   map-to-game    copy the .map file to the Mod Tools (close Radiant first; keeps a .bak)
#   build          the same as the Launcher's Build button: Compile (Full), Light (Low) and Link (close Radiant first)
#   built-to-game  copy the built map to the game, ready to play (run after building)
#   save-build     keep a copy of the version in the game and of the newest build, each in a folder named by date and time
#   builds         list the saved versions
#   load-build     put a saved version back in the game, by its number in that list or its name:  sync.ps1 load-build 2
# Steam may put the Mod Tools in the game's folder or in a folder of their own. This finds either.
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('where', 'import', 'from-game', 'to-game', 'map-to-game', 'build', 'built-to-game', 'save-build', 'builds', 'load-build')]
    [string]$Action,
    [string]$Which  # for load-build: the number or the name of a saved version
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

# --- Saved versions: one folder each, named by when it was built. They go on the game's drive, because each one is about 2 GB.
# Nobody gets these without asking: once you have saved one, every build is kept from then on, as soon as it is done
$Builds = (Split-Path -Qualifier $Game) + '\Sunnyvale builds'
$English = [Globalization.CultureInfo]::InvariantCulture

function Get-BuildTime($folder) {
    # When the version in this folder was built, or nothing if there isn't one
    $ff = Get-Item -LiteralPath "$folder\zone\$MapName.ff" -ErrorAction SilentlyContinue
    if ($ff) { $ff.LastWriteTime }
}

function Get-Builds {
    # The saved versions, newest first. A copy that was cut short keeps "(not finished)" in its name and doesn't count
    @(Get-ChildItem -LiteralPath $Builds -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -notlike '*(not finished)' -and (Get-BuildTime $_.FullName) } | Sort-Object { Get-BuildTime $_.FullName } -Descending)
}

function Assert-GameClosed {
    foreach ($f in Get-ChildItem -Path "$GameUser\zone\*" -Include *.ff, *.xpak -File -ErrorAction SilentlyContinue) {
        try { ([IO.File]::Open($f.FullName, 'Open', 'ReadWrite', 'None')).Close() }
        catch { throw "The game has the map open, so its files can't be replaced yet. Close Black Ops III and run this again. Nothing was changed." }
    }
}

function Save-Build($from) {
    # Keeps the version in this folder, unless it has been kept already. Returns the name of its own folder
    $when = Get-BuildTime $from
    if (-not $when) { return }
    $name = $when.ToString('yyyy-MM-dd h.mm tt', $English)
    if (Test-Path -LiteralPath "$Builds\$name") { return $name }
    $size = (Get-ChildItem -LiteralPath $from -Recurse -File | Measure-Object Length -Sum).Sum
    $room = (Get-PSDrive -Name $Builds.Substring(0, 1)).Free
    if ($room -lt $size + 1GB) { throw ("There isn't room to save this version. It needs {0:N1} GB and {1} has {2:N1} GB free. Delete an old folder from {3} first." -f ($size / 1GB), $Builds.Substring(0, 2), ($room / 1GB), $Builds) }
    $part = "$Builds\$name (not finished)"
    New-Item -ItemType Directory -Force -Path $part | Out-Null
    Copy-Folder $from $part
    Add-MenuFile $part  # the Mod Tools don't make one, and without it a saved version can't be given to anybody else
    foreach ($f in Get-ChildItem -LiteralPath "$from\zone" -File) {
        if ((Get-Item -LiteralPath "$part\zone\$($f.Name)").Length -ne $f.Length) { throw "$($f.Name) didn't copy in full, so this version was not saved." }
    }
    $about = @("Built $($when.ToString('dddd, MMMM d, yyyy, h:mm tt', $English))")
    if (Get-Command git -ErrorAction SilentlyContinue) {
        # The last change to the map before it was built, to tell the versions apart
        $about += @(& git -C $Repo log -1 --no-merges "--before=$($when.ToString('yyyy-MM-ddTHH:mm:ss', $English))" '--format=%s (%h)' -- map usermap tools)
    }
    Set-Content -LiteralPath "$part\about.txt" -Encoding utf8 -Value $about
    Rename-Item -LiteralPath $part -NewName $name
    $name
}

function Add-MenuFile($folder) {
    # The game's menu reads usermap.info. It is only made once, so you can edit it, and a saved version gets the game's own copy
    if (Test-Path -LiteralPath "$folder\usermap.info") { return }
    if (Test-Path -LiteralPath "$GameUser\usermap.info") { Copy-Item -LiteralPath "$GameUser\usermap.info" -Destination "$folder\usermap.info"; return }
    Set-Content -LiteralPath "$folder\usermap.info" -Encoding ascii -Value @(
        "mapName `"$MapName`"", "title `"$Title`"", 'description "A trailer park on a hot summer day."',
        'isZombieMap 1', 'maxPlayers 4', 'isModMap 0')
}

if ($Action -eq 'where') {
    $tell = if (-not $Tools) { 'not installed, or still downloading' } elseif ($Tools -eq $Game) { 'inside the game folder' } else { $Tools }
    $made = if ($Tools -and (Test-Path -LiteralPath $ToolsMap)) { $ToolsMap } else { 'not created yet' }
    Write-Host "Game:      $Game"
    Write-Host "Mod Tools: $tell"
    Write-Host "Your map:  $made"
    $kept = Get-Builds
    if ($kept) { Write-Host "Saved:     $($kept.Count) in $Builds" }
    return
}
if ($Action -eq 'save-build') {
    $from = @($GameUser, $ToolsUser) | Where-Object { Get-BuildTime $_ } | Select-Object -Unique
    if (-not $from) { throw 'Nothing has been built yet, so there is nothing to save.' }
    Write-Host 'Saving. Each version is about 2 GB, so this can take a minute or two...'
    $from | ForEach-Object { Save-Build $_ } | Select-Object -Unique | ForEach-Object { Write-Host "Saved in $Builds\$_" }
    return
}
if ($Action -eq 'builds' -or ($Action -eq 'load-build' -and -not $Which)) {
    $now, $n = (Get-BuildTime $GameUser), 0
    $kept = Get-Builds
    if (-not $kept) { Write-Host "Nothing is saved yet. Run:  powershell -ExecutionPolicy Bypass -File sync.ps1 save-build"; return }
    Write-Host "Saved in $Builds, newest first:"
    foreach ($b in $kept) {
        $n++
        $when = Get-BuildTime $b.FullName
        $note = Get-Content -LiteralPath "$($b.FullName)\about.txt" -Encoding utf8 -ErrorAction SilentlyContinue | Select-Object -Skip 1 -First 1
        Write-Host ('{0,3}.  {1,-20} {2}{3}' -f $n, $b.Name, $(if ($now -and [Math]::Abs(($when - $now).TotalSeconds) -lt 3) { '[in the game now]  ' }), $note)
    }
    Write-Host 'To play one:  powershell -ExecutionPolicy Bypass -File sync.ps1 load-build 1   (with its number or its name)'
    return
}
if ($Action -eq 'load-build') {
    $kept = Get-Builds
    $pick = if ($Which -match '^\d{1,3}$') { $kept | Select-Object -Skip ([int]$Which - 1) -First 1 } else { $kept | Where-Object { $_.Name -eq $Which.Trim() } | Select-Object -First 1 }
    if (-not $pick -or $Which -eq '0') { throw "There is no saved version called '$Which'. Run sync.ps1 builds to see them." }
    Assert-GameClosed
    $was = Save-Build $GameUser  # so the version it replaces is never lost
    # Your own menu file stays as it is, in case you have edited it
    Copy-Folder $pick.FullName $GameUser $(if (Test-Path -LiteralPath "$GameUser\usermap.info") { '^(about\.txt|usermap\.info)$' } else { '^about\.txt$' })
    Write-Host "Loaded $($pick.Name) into the game."
    if ($was -and $was -ne $pick.Name) { Write-Host "The version it replaced is saved as $was" }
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
        if (Test-Path -LiteralPath $Builds) {
            Write-Host 'Saving this version. It can take a minute or two...'
            Write-Host "Saved in $Builds\$(Save-Build $ToolsUser)"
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
        Assert-GameClosed
        $keep = Test-Path -LiteralPath $Builds
        if ($keep) { $was = Save-Build $GameUser }
        Copy-Folder $ToolsUser $GameUser
        Add-MenuFile $GameUser
        Write-Host "Copied to $GameUser"
        if ($keep) {
            if ($was) { Write-Host "The version it replaced is saved as $was" }
            Write-Host "This one is saved as $(Save-Build $ToolsUser)"
        }
    }
}
Write-Host "Done: $Action (Mod Tools folder: $Tools)"
