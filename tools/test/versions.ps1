# Tests the version numbers in sync.ps1 without touching the game, the Mod Tools or the saved builds. It copies the script to a
# temporary folder with a pretend game, pretend Mod Tools and a pretend compiler. Run it after changing sync.ps1. Takes about half a minute:
#   powershell -ExecutionPolicy Bypass -File tools/test/versions.ps1
$ErrorActionPreference = 'Stop'
$repo = (Get-Item "$PSScriptRoot\..\..").FullName
$box = Join-Path ([IO.Path]::GetTempPath()) "sunnyvale-versions-$PID"
$g, $t, $r, $map = "$box\game", "$box\tools", "$box\repo", 'zm_dead_end_acres'
New-Item -ItemType Directory -Force "$g\usermaps\$map\zone", "$t\usermaps\$map\zone", "$t\map_source\zm", $r | Out-Null
Set-Content -LiteralPath "$t\map_source\zm\$map.map" 'map'
Set-Content -LiteralPath "$r\game-path.txt" $g, $t

# The script itself, with another place for saved builds, and with one line in place of the four steps of a build
$s = [IO.File]::ReadAllText("$repo\sync.ps1")
$place = "(Split-Path -Qualifier `$Game) + '\Sunnyvale builds'"
$from, $to = $s.IndexOf('        $steps = @('), $s.IndexOf('        if ($new) { Set-Version')
if ($s.IndexOf($place) -lt 0 -or $from -lt 0 -or $to -lt $from) { throw 'sync.ps1 has changed. Update the markers in tools/test/versions.ps1.' }
$s = $s.Substring(0, $from) + "        Set-Content -LiteralPath `"`$ToolsUser\zone\`$MapName.ff`" (Get-Random)`r`n" + $s.Substring($to)
[IO.File]::WriteAllText("$r\sync.ps1", $s.Replace($place, "'$box\builds'"))

$script:bad = 0
function Run {
    # What the command said, with STOPPED in front if it refused
    $list = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "`"$r\sync.ps1`"") + $args
    $p = Start-Process powershell -ArgumentList $list -NoNewWindow -Wait -PassThru -RedirectStandardOutput "$box\out.txt" -RedirectStandardError "$box\err.txt"
    $(if ($p.ExitCode) { 'STOPPED ' }) + (Get-Content -LiteralPath "$box\out.txt" -Raw) + (Get-Content -LiteralPath "$box\err.txt" -Raw)
}
function Check($what, $good, $said) { if ($good) { "  ok    $what" } else { $script:bad++; "  WRONG $what"; if ($said) { "        it said: $($said.Trim())" } } }
function Set-Log($text) { [IO.File]::WriteAllText("$r\CHANGELOG.md", $text) }
function Menu { (Get-Content -LiteralPath "$g\usermaps\$map\usermap.info" | Select-Object -Skip 1 -First 1) -replace '^title "|"$' }
function Saved { @(Get-ChildItem -LiteralPath "$box\builds" -Directory).Name }
$first = "# Version history`n`n## 0.2: Second`n`n*Being made*`n`n- Randy's`n`n## 0.1: First`n`n*28 December 2026, 11:30 AM*`n`n- The start`n"

try {
    Set-Log $first
    $said = Run build
    Check "someone who keeps no builds can build, and their history isn't touched" ($said -match 'Building 0\.2: Second' -and [IO.File]::ReadAllText("$r\CHANGELOG.md") -eq $first) $said
    New-Item -ItemType Directory "$box\builds" | Out-Null
    Start-Sleep -Seconds 3
    $said = Run build
    Check 'a kept build has its number in its name' ((Saved) -match '^0\.2 \(\d{4}-\d\d-\d\d ') $said
    Check 'the history gets the date and time' ((Get-Content -LiteralPath "$r\CHANGELOG.md")[4] -match '^\*\d+ \w+ \d{4}, \d+:\d\d [AP]M\*$')
    $said = Run build
    Check 'it refuses to build the same version again' ($said -match '^STOPPED' -and $said -match 'no new version to build') $said
    $said = Run built-to-game
    Check "the game's menu shows the number" ((Menu) -eq 'Dead End Acres 0.2') (Menu)
    Set-Log ([IO.File]::ReadAllText("$r\CHANGELOG.md").Replace('## 0.2: Second', "## 0.2.1: A fix`n`n*Being made*`n`n- Fixed`n`n## 0.2: Second"))
    Start-Sleep -Seconds 3
    $said = (Run build) + (Run built-to-game)
    Check 'the next version replaces it, and the old one stays saved once' ((Menu) -eq 'Dead End Acres 0.2.1' -and (Saved).Count -eq 2) $said
    $file = "$g\usermaps\$map\usermap.info"
    [IO.File]::WriteAllText($file, [IO.File]::ReadAllText($file).Replace('Dead End Acres', 'Another name'))
    $said = Run load-build 0.2
    Check 'an old version comes back by its number, and a name changed by hand stays' ((Menu) -eq 'Another name 0.2') $said
    Start-Sleep -Seconds 3
    Set-Content -LiteralPath "$t\usermaps\$map\zone\$map.ff" 'made with the Launcher'
    $said = (Run save-build) + (Run built-to-game)
    Check 'a build made with the Launcher gets no number, even within the same minute' ((Menu) -eq 'Another name' -and (Saved).Count -eq 3) $said
    $said = Run load-build 0.9
    Check "it says so when a version doesn't exist" ($said -match '^STOPPED' -and $said -match "no saved version called '0\.9'") $said
    Check 'nothing is shared without share-path.txt' (-not (Test-Path -LiteralPath "$box\drive")) $said
    $said = Run share
    Check 'share says what it needs' ($said -match '^STOPPED' -and $said -match 'share-path\.txt') $said
    Set-Content -LiteralPath "$r\share-path.txt" "$box\my drive"
    $said = Run built-to-game
    Check "a missing shared folder is only a warning, and the map is still copied" ($said -notmatch '^STOPPED' -and $said -match 'NOT SHARED' -and $said -match 'Copied to') $said
    New-Item -ItemType Directory "$box\my drive\zm_dead_end_acres" | Out-Null
    $said = Run load-build 0.2.1
    Check "loading an old version doesn't share it" (-not (Test-Path -LiteralPath "$box\my drive\Sunnyvale.zip")) $said
    $said = Run share
    Expand-Archive -LiteralPath "$box\my drive\Sunnyvale.zip" -DestinationPath "$box\friend"
    $same = (Get-FileHash "$box\friend\$map\zone\$map.ff").Hash -eq (Get-FileHash "$g\usermaps\$map\zone\$map.ff").Hash
    Check 'the zip holds the version in the game, in a folder of its own' ($same -and (Test-Path "$box\friend\$map\usermap.info") -and $said -match 'Shared version 0\.2\.1') $said
    Check "the note says which version, and other files in the folder stay" ((Get-Content -LiteralPath "$box\my drive\How to install Sunnyvale.txt" -TotalCount 1) -match 'version 0\.2\.1' -and (Test-Path "$box\my drive\zm_dead_end_acres"))
    $said = Run share
    Check "the same build isn't shared twice" ($said -match 'Already shared') $said
    $said = Run built-to-game
    Check 'copying a newer build to the game replaces the zip' ($said -match 'Shared the build from') $said
}
finally { Remove-Item -LiteralPath $box -Recurse -Force -ErrorAction SilentlyContinue }
if ($bad) { "`n$bad of these went wrong."; exit 1 } else { "`nAll good." }
