# Send pending text to the existing notify channel.
# Success: logs/send-<date>.log, exit 0. Failure: logs/fail-<date>.log, exit 1.
# Channel address and keyword stay inside notify.ps1; this script never reads or logs them.
param(
    [string]$TextPath = ""
)

$ErrorActionPreference = "Stop"
$base = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $TextPath) { $TextPath = Join-Path $base "data\pending.txt" }
$date = Get-Date -Format "yyyy-MM-dd"
$stamp = Get-Date -Format "yyyy-MM-ddTHH:mm:ss"

function Write-LogFile($name, $lines) {
    $dir = Join-Path $base "logs"
    if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
    $path = Join-Path $dir $name
    Add-Content -LiteralPath $path -Value $lines -Encoding UTF8
}

if (-not (Test-Path -LiteralPath $TextPath)) {
    Write-LogFile "fail-$date.log" @("[$stamp] pending file missing: $TextPath")
    exit 1
}

$text = Get-Content -LiteralPath $TextPath -Raw -Encoding UTF8
if ([string]::IsNullOrWhiteSpace($text)) {
    Write-LogFile "fail-$date.log" @("[$stamp] pending text is empty")
    exit 1
}

$notify = "C:\Users\xyh\.rn-ops\notify.ps1"
$raw = & powershell -NoProfile -File $notify -Text $text 2>&1
$exitCode = $LASTEXITCODE
$rawText = ($raw | Out-String).Trim()

$parsed = $null
try { $parsed = $rawText | ConvertFrom-Json } catch { $parsed = $null }

$ok = $false
$code = $null
$msg = $null
$messageId = $null

if ($exitCode -eq 0 -and $parsed -ne $null) {
    $isOk = $true
    if ($parsed.PSObject.Properties.Name -contains "ok" -and $parsed.ok -eq $false) { $isOk = $false }
    if ($parsed.PSObject.Properties.Name -contains "code") {
        $code = $parsed.code
        if ($code -ne 0) { $isOk = $false }
    }
    if ($parsed.PSObject.Properties.Name -contains "msg") { $msg = $parsed.msg }
    if ($parsed.PSObject.Properties.Name -contains "message_id") { $messageId = $parsed.message_id }
    $ok = $isOk
}

if ($ok) {
    $idPart = if ($messageId) { "message_id: $messageId" } else { "code: $code msg: $msg" }
    Write-LogFile "send-$date.log" @(
        "[$stamp] send ok",
        "response: $rawText",
        $idPart
    )
    exit 0
} else {
    Write-LogFile "fail-$date.log" @(
        "[$stamp] send failed",
        "exitCode: $exitCode",
        "response: $rawText"
    )
    exit 1
}
