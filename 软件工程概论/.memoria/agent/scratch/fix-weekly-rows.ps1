# -*- coding: utf-8 -*-
# Mark weekly-homework.md rows 23/24 (8.5 / 8.6) as done and attach answer link.
# Chinese literals are built from char codes to avoid ANSI/UTF-8 ambiguity in PS 5.1.
$p = 'assignments/weekly-homework.md'
Copy-Item $p '.memoria/agent/scratch/weekly-homework.bak.md' -Force

$bytes = [IO.File]::ReadAllBytes((Resolve-Path $p))
$hasBom = ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF)
$enc = New-Object System.Text.UTF8Encoding($hasBom)
$t = [IO.File]::ReadAllText((Resolve-Path $p), $enc)
$nl = if ($t.Contains("`r`n")) { "`r`n" } else { "`n" }
$lines = $t -split "`r`n|`n"

$box  = [string][char]0x2610   # ballot box
$tick = [string][char]0x2611   # ballot box with check
$label = -join ([char]0x5B8C, [char]0x6574, [char]0x4F5C, [char]0x7B54)  # wan-zheng-zuo-da

$old  = '| ' + $box + ' |'
$new  = '| ' + $tick + ' [[8.5-8.6-online-bookstore|8.5/8.6 ' + $label + ']] |'

$changed = 0
foreach ($i in 22, 23) {
    if ($lines[$i].EndsWith($old)) {
        $lines[$i] = $lines[$i].Substring(0, $lines[$i].Length - $old.Length) + $new
        $changed++
    } else {
        Write-Output ("MISS line " + ($i + 1))
    }
}
[IO.File]::WriteAllText((Resolve-Path $p), ($lines -join $nl), $enc)
Write-Output ("changed=" + $changed + " bom=" + $hasBom + " crlf=" + ($nl.Length -eq 2))
