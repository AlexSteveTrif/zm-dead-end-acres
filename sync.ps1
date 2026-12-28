# Syncs this project with the Black Ops III install.
#   import     first time only: copy the new template map from the game into this project
#   from-game  copy the Radiant .map file into this project (run after saving in Radiant)
#   to-game    copy scripts and zone files into the game (run before building)
#   map-to-game  copy the .map file into the game (close Radiant first; keeps a .bak)
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('import', 'from-game', 'to-game', 'map-to-game')]
    [string]$Action
)
$ErrorActionPreference = 'Stop'
$MapName = 'zm_dead_end_acres'
$Repo = $PSScriptRoot

function Find-Game {
    $cfg = Join-Path $Repo 'game-path.txt'
    if (Test-Path -LiteralPath $cfg) {
        $p = (Get-Content -LiteralPath $cfg -TotalCount 1).Trim()
        if (Test-Path -LiteralPath $p) { return $p }
        throw "game-path.txt points to a folder that does not exist: $p"
    }
    $vdf = 'C:\Program Files (x86)\Steam\steamapps\libraryfolders.vdf'
    if (Test-Path -LiteralPath $vdf) {
        foreach ($m in [regex]::Matches((Get-Content -LiteralPath $vdf -Raw), '"path"\s+"([^"]+)"')) {
            $lib = $m.Groups[1].Value.Replace('\\', '\')
            $p = "$lib\steamapps\common\Call of Duty Black Ops III"
            if (Test-Path -LiteralPath $p) { return $p }
        }
    }
    throw 'Black Ops III was not found. Install it, or put its full folder path in game-path.txt.'
}

function Copy-Usermap($from, $to) {
    New-Item -ItemType Directory -Force -Path $to | Out-Null
    # zone holds compiled output, so it never moves in either direction
    Get-ChildItem -LiteralPath $from -Force | Where-Object { $_.Name -ne 'zone' } | ForEach-Object {
        Copy-Item -LiteralPath $_.FullName -Destination $to -Recurse -Force
    }
}

$Game = Find-Game
$GameUser = Join-Path $Game "usermaps/$MapName"
$GameMap = Join-Path $Game "map_source/zm/$MapName.map"
$RepoUser = Join-Path $Repo 'usermap'
$RepoMap = Join-Path $Repo "map/$MapName.map"

function Need($path, $hint) {
    if (-not (Test-Path -LiteralPath $path)) { throw "Missing: $path. $hint" }
}
$hintNew = "Create $MapName in the Mod Tools Launcher first."

switch ($Action) {
    'import' {
        if (Test-Path -LiteralPath $RepoUser) { throw 'Already imported. Use from-game or to-game.' }
        Need $GameUser $hintNew
        Need $GameMap $hintNew
        Copy-Usermap $GameUser $RepoUser
        New-Item -ItemType Directory -Force -Path (Split-Path $RepoMap) | Out-Null
        Copy-Item -LiteralPath $GameMap -Destination $RepoMap -Force
    }
    'from-game' {
        Need $RepoUser 'Run import first.'
        Need $GameMap $hintNew
        Copy-Item -LiteralPath $GameMap -Destination $RepoMap -Force
    }
    'to-game' {
        Need $RepoUser 'Run import first.'
        Need $GameUser $hintNew
        Copy-Usermap $RepoUser $GameUser
    }
    'map-to-game' {
        Need $RepoMap 'Run import first.'
        Need $GameMap $hintNew
        Copy-Item -LiteralPath $GameMap -Destination "$GameMap.bak" -Force
        Copy-Item -LiteralPath $RepoMap -Destination $GameMap -Force
    }
}
Write-Host "Done: $Action (game folder: $Game)"
