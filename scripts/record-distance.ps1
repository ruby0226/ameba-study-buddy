# 期末 HC-SR04 測試紀錄：每次擺好後按 Enter，從序列埠讀 1 秒讀值或等事件，自動記錄
# 距離準確度（不同距離、材質、角度）：
#   powershell -ExecutionPolicy Bypass -File scripts\record-distance.ps1 -Port COM3 -Condition 距離 -Actual 30 -Target 書本 -Angle 0
# 事件（坐太近、揮手、摸頭、離開）：
#   powershell -ExecutionPolicy Bypass -File scripts\record-distance.ps1 -Port COM3 -Condition 應用 -Event TOO_CLOSE -Seconds 10
param(
    [Parameter(Mandatory = $true)][string]$Port,
    [Parameter(Mandatory = $true)][string]$Condition,
    [double]$Actual = 0,
    [string]$Target = '書本',
    [int]$Angle = 0,
    [double]$Tolerance = 1,
    [string]$Event = '',
    [int]$Seconds = 10,
    [int]$Count = 10,
    [string]$Out = ''
)
$ErrorActionPreference = 'Stop'
if (-not $Out) { $Out = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) '..\期末_測試紀錄.csv' }

$serial = New-Object System.IO.Ports.SerialPort $Port, 115200
$serial.ReadTimeout = 200
$serial.NewLine = "`n"
try { $serial.Open() } catch { throw "打不開 $Port，請確認板子有插上、Serial Monitor 已關閉" }

function Read-Lines([double]$sec) {
    $lines = New-Object System.Collections.ArrayList
    $watch = [Diagnostics.Stopwatch]::StartNew()
    while ($watch.Elapsed.TotalSeconds -lt $sec) {
        try { [void]$lines.Add($serial.ReadLine().Trim()) } catch {}
    }
    return $lines
}
function Median([double[]]$v) { $s = $v | Sort-Object; return $s[[int][Math]::Floor($s.Count / 2)] }

try {
    $null = Read-Lines 1.5
    if (-not $Event) { $serial.Write('r') }   # 開原始讀值模式，每 100 毫秒一筆
    $existing = if (Test-Path $Out) { @(Import-Csv $Out -Encoding UTF8 | Where-Object { $_.'條件' -eq $Condition }).Count } else { 0 }
    $what = if ($Event) { "$Seconds 秒內出現 $Event" } else { "實際 $Actual 公分，$Target，$Angle 度，誤差 $Tolerance 公分內" }
    Write-Host "條件：$Condition　預期：$what　共 $Count 次（已有 $existing 筆）" -ForegroundColor Cyan

    for ($i = 1; $i -le $Count; $i++) {
        $id = '{0}-{1:D2}' -f $Condition, ($existing + $i)
        $key = Read-Host "`n[$id] 擺好後按 Enter 開始（s 跳過、q 結束）"
        if ($key -eq 'q') { break }
        if ($key -eq 's') { continue }
        $serial.DiscardInBuffer()
        $reading = ''; $err = ''; $validCount = ''; $seen = ''; $delay = ''; $ok = $false
        if ($Event) {
            $watch = [Diagnostics.Stopwatch]::StartNew()
            while ($watch.Elapsed.TotalSeconds -lt $Seconds -and -not $seen) {
                foreach ($l in (Read-Lines 0.2)) {
                    if ($l -like "EVENT,*,$Event") { $seen = $Event; $delay = [Math]::Round($watch.Elapsed.TotalSeconds, 1) }
                }
            }
            $ok = [bool]$seen
            $actualText = if ($seen) { "$delay 秒出現 $Event" } else { "$Seconds 秒內沒有 $Event" }
        } else {
            $values = @()
            $total = 0
            foreach ($l in (Read-Lines 1.0)) {
                $f = $l.Split(',')
                if ($f[0] -eq 'RAW' -and $f.Count -ge 3) {
                    $total++
                    $cm = [double]$f[2]
                    if ($cm -ge 2 -and $cm -le 400) { $values += $cm }
                }
            }
            $validCount = "$($values.Count)/$total"
            if ($values.Count -gt 0) {
                $reading = [Math]::Round((Median $values), 1)
                $err = [Math]::Round($reading - $Actual, 1)
                $ok = [Math]::Abs($err) -le $Tolerance
                $actualText = "讀值 $reading 公分，誤差 $err 公分，有效 $validCount"
            } else {
                $actualText = "量不到，有效 $validCount"
            }
        }
        $verdict = if ($ok) { '是' } else { '否' }
        Write-Host "  實際：$actualText　符合預期：$verdict" -ForegroundColor $(if ($ok) { 'Green' } else { 'Yellow' })
        $note = Read-Host '  備註（可空白）'
        [pscustomobject]@{
            '條件' = $Condition; '測試編號' = $id; '實際距離cm' = $(if ($Event) { '' } else { $Actual })
            '物體' = $(if ($Event) { '' } else { $Target }); '角度' = $(if ($Event) { '' } else { $Angle })
            '讀值cm' = $reading; '誤差cm' = $err; '有效次數' = $validCount
            '事件' = $seen; '反應秒數' = $delay; '預期' = $what; '是否符合預期' = $verdict; '備註' = $note
            '時間' = (Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
        } | Export-Csv -Path $Out -Append -NoTypeInformation -Encoding UTF8
    }
    if (-not $Event) { $serial.Write('r') }
} finally {
    $serial.Close()
}
if (Test-Path $Out) {
    $rows = @(Import-Csv $Out -Encoding UTF8 | Where-Object { $_.'條件' -eq $Condition })
    $pass = @($rows | Where-Object { $_.'是否符合預期' -eq '是' }).Count
    Write-Host "`n$Condition：$pass / $($rows.Count) 符合預期，紀錄在 $Out" -ForegroundColor Cyan
}
