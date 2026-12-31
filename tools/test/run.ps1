# Tests the finished map without the game: walking, doors, escaping, zombie paths, training, and spots where you could camp.
# The map comes from map/prefabs/blocks.map and the walking code from tools/walk.html. Each test runs in its own hidden
# Edge window, a few at a time. Takes about half a minute.
param([string[]]$Tests = @('walk', 'escape', 'reach', 'train 1 19 2 3', 'train 20 4 5 6', 'train 21 7 8 9', 'train 16 10 11 12', 'train 22 23 24 14', 'train 15 28 29 30', 'train N W E', 'train S C P'), [int]$Seconds = 110, [int]$AtOnce = 8)
$ErrorActionPreference = 'Stop'
$Tests = $Tests -split ',' | ForEach-Object Trim  # so "-Tests walk,escape" works too
$edge = @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe", "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe") | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
if (-not $edge) { throw 'Microsoft Edge was not found.' }
$park = & py (Join-Path $PSScriptRoot 'park.py')
if ($LASTEXITCODE -or -not $park) { throw 'The map could not be read. Run py tools/greybox.py first.' }
$temp = Join-Path ([IO.Path]::GetTempPath()) "sunnyvale-test-$PID"
New-Item -ItemType Directory -Force -Path $temp | Out-Null
$html = [IO.File]::ReadAllText((Join-Path $PSScriptRoot '..\walk.html'))
$from = $html.IndexOf("'use strict';"); $to = $html.IndexOf('// ---- Turning shapes into triangles')     # the walking and zombie code only
if ($from -lt 0 -or $to -lt 0) { throw 'tools/walk.html has changed. Update the markers in tools/test/run.ps1.' }
$code = $html.Substring($from, $to - $from).Replace('/*LAYOUT*/null', $park) + "`nlet castShadows = () => {}, flash = () => {};`n" + [IO.File]::ReadAllText("$PSScriptRoot\shared.js")
$jobs = @(foreach ($t in $Tests) { [pscustomobject]@{ Name = $t; Id = ($t -replace '\W', '-'); File = ''; Proc = $null; Clock = $null; Said = '' } })

function Start-Test($j) {
    $name, $keys = $j.Name.Split(' '); $f = "$temp\$($j.Id).html"; $j.File = "$temp\$($j.Id).txt"
    $list = '[' + (($keys | ForEach-Object { "'$_'" }) -join ',') + ']'
    [IO.File]::WriteAllText($f, "<!DOCTYPE html><meta charset=utf-8><body><script>`n$code`nconst KEYS = $list; let report; try { report = (() => {`n$([IO.File]::ReadAllText("$PSScriptRoot\$name.js"))`n})(); } catch (e) { report = 'ERROR ' + (e.stack || e); }`ndocument.body.innerHTML = '<pre id=out>' + JSON.stringify(report, null, 1).replace(/</g, '(') + '</pre>';`n</script></body>")
    $j.Proc = Start-Process -FilePath $edge -PassThru -WindowStyle Hidden -RedirectStandardOutput $j.File -RedirectStandardError "$($j.File).err" -ArgumentList '--headless=new', '--disable-gpu', '--no-first-run', "--user-data-dir=`"$temp\profile-$($j.Id)`"", '--virtual-time-budget=500', '--dump-dom', "`"file:///$($f.Replace('\', '/'))`""
    $j.Clock = [Diagnostics.Stopwatch]::StartNew()
}

while ($jobs | Where-Object { -not $_.Said }) {
    foreach ($j in $jobs | Where-Object { $_.Proc -and -not $_.Said }) {
        $text = ''
        if (Test-Path -LiteralPath $j.File) { $r = New-Object IO.StreamReader([IO.File]::Open($j.File, 'Open', 'Read', 'ReadWrite')); $text = $r.ReadToEnd(); $r.Close() }
        if ($text -match '(?s)<pre id="out">(.*?)</pre>') { $j.Said = $Matches[1] }
        elseif ($j.Clock.Elapsed.TotalSeconds -gt $Seconds) { $j.Said = "FAIL: no result after $Seconds seconds" }
        if ($j.Said -and -not $j.Proc.HasExited) { $null = $j.Proc.WaitForExit(2000); if (-not $j.Proc.HasExited) { $j.Proc.Kill() } }
    }
    $busy = @($jobs | Where-Object { $_.Proc -and -not $_.Said }).Count
    $jobs | Where-Object { -not $_.Proc } | Select-Object -First ([Math]::Max(0, $AtOnce - $busy)) | ForEach-Object { Start-Test $_ }
    Start-Sleep -Milliseconds 150
}
$bad = 0
foreach ($j in $jobs) { "== $($j.Name) =="; $j.Said; if ($j.Said -match 'STUCK|ERROR|"bad"|FAIL') { $bad++ } }
"== camping =="; $said = & py (Join-Path $PSScriptRoot 'camping.py') 2>&1; if ($LASTEXITCODE) { $bad++; $said | Select-Object -Last 14 } else { $said | Select-Object -Last 2 }
Start-Sleep -Milliseconds 500
Remove-Item -LiteralPath $temp -Recurse -Force -ErrorAction SilentlyContinue
if ($bad) { "`n$bad test(s) need a look."; exit 1 } else { "`nAll good." }
