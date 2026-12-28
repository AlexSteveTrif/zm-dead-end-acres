# Tests the 3D version of the map without drawing it: walking, doors, escaping, zombie paths and training.
# Runs each test in its own hidden Edge window, all at once. Takes about 15 seconds.
param([string[]]$Tests = @('walk', 'escape', 'reach', 'train 1 2 3 4', 'train 5 6 7 8', 'train 9 10 11 12', 'train N W E S'), [int]$Seconds = 85)
$ErrorActionPreference = 'Stop'
$edge = @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe", "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe") | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
if (-not $edge) { throw 'Microsoft Edge was not found.' }
$page = Join-Path $PSScriptRoot '..\..\docs\sunnyvale-3d.html'
$temp = Join-Path ([IO.Path]::GetTempPath()) "sunnyvale-test-$PID"
New-Item -ItemType Directory -Force -Path $temp | Out-Null
$html = [IO.File]::ReadAllText($page)
$from = $html.IndexOf("'use strict';"); $to = $html.IndexOf('// ---- Turning shapes into triangles')     # the walking and zombie code only
if ($from -lt 0 -or $to -lt 0) { throw 'tools/walk.html has changed. Update the markers in tools/test/run.ps1.' }
$code = $html.Substring($from, $to - $from) + "`nlet castShadows = () => {}, flash = () => {};`n" + [IO.File]::ReadAllText("$PSScriptRoot\shared.js")
$jobs = foreach ($t in $Tests) {
    $name, $keys = $t.Split(' '); $id = ($t -replace '\W', '-'); $f = "$temp\$id.html"; $o = "$temp\$id.txt"
    $list = '[' + (($keys | ForEach-Object { "'$_'" }) -join ',') + ']'
    [IO.File]::WriteAllText($f, "<!DOCTYPE html><meta charset=utf-8><body><script>`n$code`nconst KEYS = $list; let report; try { report = (() => {`n$([IO.File]::ReadAllText("$PSScriptRoot\$name.js"))`n})(); } catch (e) { report = 'ERROR ' + (e.stack || e); }`ndocument.body.innerHTML = '<pre id=out>' + JSON.stringify(report, null, 1).replace(/</g, '(') + '</pre>';`n</script></body>")
    $p = Start-Process -FilePath $edge -PassThru -WindowStyle Hidden -RedirectStandardOutput $o -RedirectStandardError "$o.err" -ArgumentList '--headless=new', '--disable-gpu', '--no-first-run', "--user-data-dir=`"$temp\profile-$id`"", '--virtual-time-budget=500', '--dump-dom', "`"file:///$($f.Replace('\', '/'))`""
    [pscustomobject]@{ Name = $t; File = $o; Proc = $p }
}
$clock = [Diagnostics.Stopwatch]::StartNew(); $bad = 0
foreach ($j in $jobs) {
    $text = ''
    while ($clock.Elapsed.TotalSeconds -lt $Seconds) {
        if (Test-Path -LiteralPath $j.File) { $r = New-Object IO.StreamReader([IO.File]::Open($j.File, 'Open', 'Read', 'ReadWrite')); $text = $r.ReadToEnd(); $r.Close() }
        if ($text -match '(?s)<pre id="out">(.*?)</pre>') { break }
        Start-Sleep -Milliseconds 200
    }
    "== $($j.Name) =="
    if ($text -match '(?s)<pre id="out">(.*?)</pre>') { $Matches[1]; if ($Matches[1] -match 'STUCK|ERROR|"bad"|FAIL') { $bad++ } } else { "FAIL: no result after $Seconds seconds"; $bad++ }
}
foreach ($j in $jobs) { if (-not $j.Proc.HasExited) { $null = $j.Proc.WaitForExit(3000); if (-not $j.Proc.HasExited) { $j.Proc.Kill() } } }
Start-Sleep -Milliseconds 500
Remove-Item -LiteralPath $temp -Recurse -Force -ErrorAction SilentlyContinue
if ($bad) { "`n$bad test(s) need a look."; exit 1 } else { "`nAll good." }
