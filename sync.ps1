# Syncs this project with the Black Ops III Mod Tools and the game.
#   where          show the folders it found, and change nothing
#   import         first time only: copy the new template map into this project
#   from-game      copy the Radiant .map file into this project (run after saving in Radiant)
#   to-game        check, then copy scripts, zone files, generated blocks and our own art to the Mod Tools (run before building)
#   map-to-game    copy the .map file to the Mod Tools (close Radiant first; keeps a .bak)
#   build          the same as the Launcher's Build button: Compile (Full), Light (Low) and Link (close Radiant first)
#   built-to-game  copy the built map to the game, ready to play (run after building)
#   save-build     keep a copy of the version in the game and of the newest build, each in a folder named by version, date and time
#   builds         list the saved versions
#   load-build     put a saved version back in the game, by its number in that list or its version:  sync.ps1 load-build 0.4
#   share          put a zip of the version in the game in the folder named in share-path.txt, such as Google Drive (built-to-game does this too)
#   release        give the newest finished version its own entry on the GitHub page (run after pushing)
# Steam may put the Mod Tools in the game's folder or in a folder of their own. This finds either.
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('where', 'import', 'from-game', 'to-game', 'map-to-game', 'build', 'built-to-game', 'save-build', 'builds', 'load-build', 'share', 'release')]
    [string]$Action,
    [string]$Which  # for load-build: a saved version's number in the list, its version or its name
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

# --- Version numbers. CHANGELOG.md has an entry for every version, newest first:
#       ## 0.5: A name for it
#       *Being made*            the build puts the date and time here
$History = "$Repo\CHANGELOG.md"
$Waiting = '*Being made*'

function Get-Versions {
    # Everything in CHANGELOG.md, newest first: a number, a name, whether it has been built, and what's new in it
    if (-not (Test-Path -LiteralPath $History)) { return }
    $text = [IO.File]::ReadAllText($History).Replace("`r`n", "`n")
    foreach ($m in [regex]::Matches($text, '(?ms)^## (\d+\.\d+(?:\.\d+)?): ([^\n]+)\n+(\*[^*\n]+\*)\n(.*?)(?=^## |\z)')) {
        [pscustomobject]@{ Number = $m.Groups[1].Value; Name = $m.Groups[2].Value.Trim(); Built = $m.Groups[3].Value -ne $Waiting; Notes = $m.Groups[4].Value.Trim() }
    }
}

function Get-BuiltLine($when) { "Built $($when.ToString('dddd, MMMM d, yyyy, h:mm tt', $English))" }

function Get-Version($folder) {
    # Which version is in this folder, such as "0.4: A name for it". Its about.txt only counts if it has the same time as the
    # map, because the Launcher can put a newer build in its place without changing it
    $when, $about = (Get-BuildTime $folder), (Get-Item -LiteralPath "$folder\about.txt" -ErrorAction SilentlyContinue)
    if (-not $when -or -not $about -or [Math]::Abs(($about.LastWriteTime - $when).TotalSeconds) -ge 2) { return }
    Get-Content -LiteralPath $about.FullName -Encoding utf8 -TotalCount 1 | Where-Object { $_ -match '^\d+\.\d+(\.\d+)?: ' }
}

function Set-Version($folder, $version, $stamp) {
    # Writes down which version this build is, and with $stamp also in CHANGELOG.md when it was built
    $when = Get-BuildTime $folder
    Set-Content -LiteralPath "$folder\about.txt" -Encoding utf8 -Value @("$($version.Number): $($version.Name)", (Get-BuiltLine $when), '', $version.Notes)
    (Get-Item -LiteralPath "$folder\about.txt").LastWriteTime = $when
    if (-not $stamp -or $version.Built) { return }
    $text = [IO.File]::ReadAllText($History)
    $at = $text.IndexOf($Waiting)
    [IO.File]::WriteAllText($History, $text.Remove($at, $Waiting.Length).Insert($at, "*$($when.ToString('d MMMM yyyy, h:mm tt', $English))*"))
}

function Set-MenuVersion($folder) {
    # Puts the number after the map's name in the game's menu. The rest of the menu file stays the way you left it
    $file, $version = "$folder\usermap.info", (Get-Version $folder)
    if (-not (Test-Path -LiteralPath $file)) { return }
    $number = if ($version) { ' ' + $version.Split(':')[0] }
    [IO.File]::WriteAllText($file, [regex]::Replace([IO.File]::ReadAllText($file), '(?m)^(title "[^"\r\n]*?)( \d+\.\d+(\.\d+)?)?"', "`${1}$number`""))
}

# --- Saved versions: one folder each, named by its number and when it was built. They go on the game's drive, because each one is about 2 GB.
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
    $kept = Get-Builds | Where-Object { [Math]::Abs(((Get-BuildTime $_.FullName) - $when).TotalSeconds) -lt 3 } | Select-Object -First 1
    if ($kept) { return $kept.Name }
    $version = Get-Version $from
    $name = $when.ToString('yyyy-MM-dd h.mm tt', $English)
    if ($version) { $name = "$($version.Split(':')[0]) ($name)" }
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
    if (-not $version) {
        $about = @(Get-BuiltLine $when)
        if (Get-Command git -ErrorAction SilentlyContinue) {
            # A build without a number gets the last change to the map before it was built, to tell it apart
            $about += @(& git -C $Repo log -1 --no-merges "--before=$($when.ToString('yyyy-MM-ddTHH:mm:ss', $English))" '--format=%s (%h)' -- map usermap tools)
        }
        Set-Content -LiteralPath "$part\about.txt" -Encoding utf8 -Value $about
    }
    Set-MenuVersion $part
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

# --- Sharing: one zip of the version in the game, in a folder such as Google Drive, which uploads it by itself.
# share-path.txt has that folder's full path. Without that file, nothing is ever shared
$ShareSet = "$Repo\share-path.txt"

function Share-Build {
    # Returns what it did, in one line. The zip gets the time of the build, so the same build is never uploaded twice
    $to = Get-Content -LiteralPath $ShareSet -Encoding utf8 | ForEach-Object { $_.Trim().TrimEnd('\') } | Where-Object { $_ } | Select-Object -First 1
    if (-not $to -or -not (Test-Path -LiteralPath $to)) { throw "The folder in share-path.txt can't be found: $to. Is Google Drive running?" }
    $when = Get-BuildTime $GameUser
    if (-not $when) { throw 'There is no built map in the game yet, so there is nothing to share.' }
    $version = Get-Version $GameUser
    $name = if ($version) { "version $($version.Split(':')[0])" } else { "the build from $($when.ToString('d MMMM yyyy, h:mm tt', $English))" }
    $zip = Get-Item -LiteralPath "$to\Sunnyvale.zip" -ErrorAction SilentlyContinue
    if ($zip -and [Math]::Abs(($zip.LastWriteTime - $when).TotalSeconds) -lt 3) { return "Already shared: $name is in $to" }
    Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem
    # Made in the temporary folder first, so a zip that was cut short never reaches anybody
    $part = Join-Path ([IO.Path]::GetTempPath()) "Sunnyvale-$PID.zip"
    try {
        $out = [IO.Compression.ZipFile]::Open($part, 'Create')
        try {
            # Only what the game needs to play it. The scripts and sounds are already packed inside zone
            $files = @(Get-ChildItem -LiteralPath "$GameUser\zone" -Recurse -File) + @(Get-Item -LiteralPath "$GameUser\usermap.info" -ErrorAction SilentlyContinue)
            foreach ($f in $files) {
                $inside = "$MapName/" + $f.FullName.Substring($GameUser.Length + 1).Replace('\', '/')
                $entry = $out.CreateEntry($inside, [IO.Compression.CompressionLevel]::Fastest)
                $entry.LastWriteTime = $f.LastWriteTime
                $read = [IO.File]::Open($f.FullName, 'Open', 'Read', 'ReadWrite')
                try { $write = $entry.Open(); try { $read.CopyTo($write) } finally { $write.Dispose() } } finally { $read.Dispose() }
            }
        }
        finally { $out.Dispose() }
        (Get-Item -LiteralPath $part).LastWriteTime = $when
        Copy-Item -LiteralPath $part -Destination "$to\Sunnyvale.zip" -Force
    }
    finally { Remove-Item -LiteralPath $part -Force -ErrorAction SilentlyContinue }
    Set-Content -LiteralPath "$to\How to install Sunnyvale.txt" -Encoding utf8 -Value @(
        "Sunnyvale.zip has $name.", (Get-BuiltLine $when), '',
        'You need Black Ops III on Steam, with Zombies. Everybody who plays together needs the same version.', '',
        '1. Close Black Ops III, and download Sunnyvale.zip.',
        '2. In Steam, right-click Black Ops III, then choose Manage > Browse local files.',
        '3. Open the usermaps folder there. If there is none, make one with exactly that name.',
        "4. If it has an older $MapName folder in it, delete that folder.",
        "5. Unzip Sunnyvale.zip into usermaps. You should end up with usermaps\$MapName\zone",
        "6. Start the game, go to Zombies, and pick $Title.")
    "Shared $name in $to. Google Drive uploads it from here, so leave the PC on until it's done."
}

if ($Action -eq 'where') {
    $tell = if (-not $Tools) { 'not installed, or still downloading' } elseif ($Tools -eq $Game) { 'inside the game folder' } else { $Tools }
    $made = if ($Tools -and (Test-Path -LiteralPath $ToolsMap)) { $ToolsMap } else { 'not created yet' }
    Write-Host "Game:      $Game"
    Write-Host "Mod Tools: $tell"
    Write-Host "Your map:  $made"
    $kept = Get-Builds
    if ($kept) { Write-Host "Saved:     $($kept.Count) in $Builds" }
    if (Test-Path -LiteralPath $ShareSet) { Write-Host "Shared in: $(Get-Content -LiteralPath $ShareSet -Encoding utf8 -TotalCount 1)" }
    return
}
if ($Action -eq 'share') {
    if (-not (Test-Path -LiteralPath $ShareSet)) { throw 'Make a file called share-path.txt in this folder first, with the full path of the folder to share in.' }
    Write-Host 'Zipping the map. It can take a minute or two...'
    Write-Host (Share-Build)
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
        $version = Get-Version $b.FullName
        $note = if ($version) { $version -replace '^\S+ ' } else { Get-Content -LiteralPath "$($b.FullName)\about.txt" -Encoding utf8 -ErrorAction SilentlyContinue | Select-Object -Skip 1 -First 1 }
        Write-Host ('{0,3}.  {1,-28} {2}{3}' -f $n, $b.Name, $(if ($now -and [Math]::Abs(($when - $now).TotalSeconds) -lt 3) { '[in the game now]  ' }), $note)
    }
    Write-Host 'To play one:  powershell -ExecutionPolicy Bypass -File sync.ps1 load-build 1   (with its number in this list, or its version, such as 0.4)'
    return
}
if ($Action -eq 'load-build') {
    $kept = Get-Builds
    $ask = $Which.Trim().TrimStart('v')
    $pick = if ($ask -match '^\d{1,3}$') { $kept | Select-Object -Skip ([int]$ask - 1) -First 1 } else { $kept | Where-Object { $_.Name -eq $ask -or $_.Name.StartsWith("$ask (") } | Select-Object -First 1 }
    if (-not $pick -or $ask -eq '0') { throw "There is no saved version called '$Which'. Run sync.ps1 builds to see them." }
    Assert-GameClosed
    $was = Save-Build $GameUser  # so the version it replaces is never lost
    # Your own menu file stays as it is, in case you have edited it
    Copy-Folder $pick.FullName $GameUser $(if (Test-Path -LiteralPath "$GameUser\usermap.info") { '^usermap\.info$' })
    Set-MenuVersion $GameUser
    Write-Host "Loaded $($pick.Name) into the game."
    if ($was -and $was -ne $pick.Name) { Write-Host "The version it replaced is saved as $was" }
    return
}

if ($Action -eq 'release') {
    # There is nothing to download there, because a built map has the game's own files in it
    if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { throw "This needs GitHub's own command line tool. Install it from cli.github.com, then run:  gh auth login" }
    $newest = Get-Versions | Where-Object Built | Select-Object -First 1
    if (-not $newest) { throw 'No version in CHANGELOG.md has been built yet.' }
    $tag = "v$($newest.Number)"
    Push-Location $Repo
    try {
        & git fetch -q --tags
        if (& git status --porcelain -- CHANGELOG.md) { throw 'CHANGELOG.md has changes that are not committed yet. Commit and push them first.' }
        $commit = & git rev-parse HEAD
        if ($commit -ne (& git rev-parse '@{upstream}')) { throw 'The last commits are not on GitHub yet. Push them first.' }
        if (& gh release list --limit 200 --json tagName --jq '.[].tagName' | Where-Object { $_ -eq $tag }) { Write-Host "$tag is on the Releases page already."; return }
        $url = & gh repo view --json url --jq .url
        $file = New-TemporaryFile
        [IO.File]::WriteAllText($file.FullName, "$($newest.Notes)`n`n---`n`nThere's no ready-made download, because a built map contains the game's own files. [Here's how to install it]($url#install-it-step-by-step), and [here's what changed in every version]($url/blob/main/CHANGELOG.md).`n")
        & gh release create $tag --title "$($newest.Number): $($newest.Name)" --notes-file $file.FullName --target $commit
        $failed = $LASTEXITCODE
        Remove-Item -LiteralPath $file.FullName
        if ($failed) { throw 'GitHub said no. The message above says why.' }
    }
    finally { Pop-Location }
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
        # A few props are free models from the internet. This gets the ones that aren't here yet, with Blender's help
        & py "$Repo\tools\free_models.py"
        if ($LASTEXITCODE) { throw 'The free models could not be made ready, so nothing was sent. The message above says why.' }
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
        # The version at the top of CHANGELOG.md is the one being built. When builds are kept, each one needs a number of its own
        $keep, $new = (Test-Path -LiteralPath $Builds), (Get-Versions | Select-Object -First 1)
        if ($keep -and (-not $new -or $new.Built -and (Get-Builds | Where-Object { $_.Name.StartsWith("$($new.Number) (") }))) {
            throw "There is no new version to build. Add one at the top of CHANGELOG.md first, with a number, a name, '$Waiting' and what's new in it."
        }
        if ($new) { Write-Host "Building $($new.Number): $($new.Name)" }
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
            $said | Where-Object { $_ -match '^(\^1|ERROR)' } | Select-Object -Unique -First 8 | ForEach-Object { Write-Host "    $_" }
            if ($failed) {
                $said | Where-Object { $_ -match 'error' } | Select-Object -First 5 | ForEach-Object { Write-Host "    $_" }
                throw "The build stopped at $($s[0].Trim()). Everything it said is in build.log."
            }
        }
        if ($new) { Set-Version $ToolsUser $new $keep }
        if ($keep) {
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
        Set-MenuVersion $GameUser
        Write-Host "Copied to $GameUser"
        if ($keep) {
            if ($was) { Write-Host "The version it replaced is saved as $was" }
            Write-Host "This one is saved as $(Save-Build $ToolsUser)"
        }
        if (Test-Path -LiteralPath $ShareSet) {
            # The map is in the game by now, so a problem here is only a warning
            Write-Host 'Zipping the map to share it. It can take a minute or two...'
            try { Write-Host (Share-Build) } catch { Write-Host "NOT SHARED: $($_.Exception.Message) To try again:  sync.ps1 share" }
        }
    }
}
Write-Host "Done: $Action (Mod Tools folder: $Tools)"
