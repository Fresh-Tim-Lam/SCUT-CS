[CmdletBinding()]
param(
    [switch]$Apply,
    [string]$Root = '.',
    [string]$BackupDir = '.memoria/agent/scratch/details-backup',
    [switch]$Diff03
)

$ErrorActionPreference = 'Stop'
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch { }

$base = (Resolve-Path -LiteralPath $Root).Path
$files = Get-ChildItem -LiteralPath $base -Filter *.md -File -Recurse |
    Where-Object { $_.FullName -notmatch '\\\.memoria\\' } | Sort-Object FullName

$rows = @()
$gBlocks = 0; $gLines = 0; $gKept = 0

foreach ($f in $files) {
    $bytes = [System.IO.File]::ReadAllBytes($f.FullName)
    $text = [System.Text.Encoding]::UTF8.GetString($bytes)
    $bom = $false
    if ($text.Length -gt 0 -and [int][char]$text[0] -eq 0xFEFF) { $bom = $true; $text = $text.Substring(1) }

    $fenceBefore = ([regex]::Matches($text, '(?m)^\s*(```|~~~)')).Count
    $lines = [regex]::Split($text, "(?<=\n)")

    $kept = New-Object System.Collections.Generic.List[string]
    $inD = $false; $buf = $null; $fcount = 0; $badFence = 0
    $droppedBlocks = 0; $droppedLines = 0; $keptBlocks = 0; $unterminated = $false

    for ($i = 0; $i -lt $lines.Count; $i++) {
        $trim = $lines[$i].TrimEnd("`r", "`n").Trim()
        if (-not $inD) {
            if ($trim -match '^<details(\s|>)') {
                $inD = $true; $buf = New-Object System.Collections.Generic.List[string]; $buf.Add($lines[$i]); $fcount = 0
                continue
            }
            $kept.Add($lines[$i])
        }
        else {
            $buf.Add($lines[$i])
            if ($trim -match '^(```|~~~)') { $fcount++ }
            if ($trim -match '^</details>') {
                $inD = $false
                if ($fcount -eq 0) { $droppedBlocks++; $droppedLines += $buf.Count }
                else {
                    # block contains code fence -> MUST keep untouched
                    foreach ($b in $buf) { $kept.Add($b) }
                    $keptBlocks++
                }
                $buf = $null
            }
        }
    }
    if ($inD) { $unterminated = $true; foreach ($b in $buf) { $kept.Add($b) } }

    $out = ($kept -join '')
    $fenceAfter = ([regex]::Matches($out, '(?m)^\s*(```|~~~)')).Count

    $rows += [pscustomobject]@{
        File = $f.Name; DroppedBlocks = $droppedBlocks; DroppedLines = $droppedLines
        KeptCodeBlocks = $keptBlocks; FenceBefore = $fenceBefore; FenceAfter = $fenceAfter
        FenceSafe = ($fenceBefore -eq $fenceAfter); Unterminated = $unterminated
    }

    $gBlocks += $droppedBlocks; $gLines += $droppedLines; $gKept += $keptBlocks

    if ($Apply -and $droppedBlocks -gt 0) {
        $rel = $f.FullName.Substring($base.Length).TrimStart('\', '/')
        $dest = Join-Path $BackupDir $rel
        $dd = Split-Path -Parent $dest
        if (-not (Test-Path -LiteralPath $dd)) { New-Item -ItemType Directory -Path $dd -Force | Out-Null }
        Copy-Item -LiteralPath $f.FullName -Destination $dest -Force
        if ($bom) { $out = [string][char]0xFEFF + $out }
        [System.IO.File]::WriteAllText($f.FullName, $out, (New-Object System.Text.UTF8Encoding($false)))
    }
}

$rows | Format-Table -AutoSize
Write-Output ('TOTAL dropped_blocks={0} dropped_lines={1} kept_mermaid_blocks={2}' -f $gBlocks, $gLines, $gKept)
$unsafe = @($rows | Where-Object { -not $_.FenceSafe -or $_.Unterminated })
if ($unsafe.Count -gt 0) {
    Write-Output 'UNSAFE FILES:'
    $unsafe | ForEach-Object { Write-Output ('  - {0} fenceSafe={1} unterminated={2}' -f $_.File, $_.FenceSafe, $_.Unterminated) }
}
else { Write-Output 'CHECK OK: code-fence line count identical before/after in every file.' }

if ($Diff03) {
    Write-Output ''
    Write-Output '=== ch3: backup(after last write) vs current ==='
    $ch3 = $files | Where-Object { $_.Name -match '^03_' } | Select-Object -First 1
    $curText = [System.Text.Encoding]::UTF8.GetString([System.IO.File]::ReadAllBytes($ch3.FullName))
    $curLines = [regex]::Split($curText, "(?<=\n)") | ForEach-Object { $_.TrimEnd("`r", "`n") }
    $bkFile = Get-ChildItem -LiteralPath (Join-Path $base '.memoria\agent\backups') -Recurse -File |
        Where-Object { $_.Name -match '^03_' -and $_.FullName -match 'T112137Z-01\\files\\' } | Select-Object -First 1
    $bkLines = [regex]::Split([System.Text.Encoding]::UTF8.GetString([System.IO.File]::ReadAllBytes($bkFile.FullName)), "(?<=\n)") | ForEach-Object { $_.TrimEnd("`r", "`n") }
    Write-Output ('backup={0} bytes  current={1} bytes ; backup_lines={2} current_lines={3}' -f (Get-Item -LiteralPath $bkFile.FullName).Length, $ch3.Length, $bkLines.Count, $curLines.Count)
    $d = Compare-Object -ReferenceObject $bkLines -DifferenceObject $curLines
    $rem = @($d | Where-Object { $_.SideIndicator -eq '<=' })
    $add = @($d | Where-Object { $_.SideIndicator -eq '=>' })
    $remBlank = @($rem | Where-Object { $_.InputObject.Trim() -eq '' }).Count
    $addBlank = @($add | Where-Object { $_.InputObject.Trim() -eq '' }).Count
    Write-Output ('lost_lines={0} (blank={1})  new_lines={2} (blank={3})' -f $rem.Count, $remBlank, $add.Count, $addBlank)
    Write-Output '--- lost, non-blank (first 25) ---'
    $rem | Where-Object { $_.InputObject.Trim() -ne '' } | Select-Object -First 25 | ForEach-Object { Write-Output ('  -' + $_.InputObject) }
    Write-Output '--- new, non-blank (first 25) ---'
    $add | Where-Object { $_.InputObject.Trim() -ne '' } | Select-Object -First 25 | ForEach-Object { Write-Output ('  +' + $_.InputObject) }
}

if ($Apply) { Write-Output ('APPLIED. backups at: ' + $BackupDir) } else { Write-Output 'DRY RUN - nothing written (pass -Apply)' }
