param(
    [switch]$SkipDify
)

$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$ClientDir = Join-Path $Root "dify_web_client"
$NotesDir = "G:\AgentLab\notes"
$WebPort = 8787
$ToolPort = 8790

function Test-PortListening {
    param([int]$Port)
    $listener = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    return $null -ne $listener
}

function Start-HiddenService {
    param(
        [string]$Name,
        [string]$Command
    )

    Start-Process powershell.exe -WindowStyle Hidden -ArgumentList "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", $Command
    Write-Host "Started $Name."
}

if (-not (Test-Path $NotesDir)) {
    New-Item -ItemType Directory -Force -Path $NotesDir | Out-Null
}

if (-not $SkipDify) {
    try {
        wsl -d Ubuntu-Dify --user root -- bash -lc "cd /opt/agentlab/projects/dify/docker && docker compose up -d"
    } catch {
        Write-Warning "Skipped local Dify startup. Current app can still use Dify Cloud API."
    }
}

if (-not (Test-PortListening -Port $ToolPort)) {
    $toolCommand = "Set-Location -LiteralPath '$ClientDir'; `$env:NOTES_DIR='$NotesDir'; python .\tool_service.py"
    Start-HiddenService -Name "save-note tool on $ToolPort" -Command $toolCommand
} else {
    Write-Host "Save-note tool already running on port $ToolPort."
}

if (-not (Test-PortListening -Port $WebPort)) {
    if (-not $env:DIFY_API_KEY) {
        throw "DIFY_API_KEY is not set. Set it before starting the web backend."
    }

    $webCommand = "Set-Location -LiteralPath '$ClientDir'; python .\server.py"
    Start-HiddenService -Name "web client on $WebPort" -Command $webCommand
} else {
    Write-Host "Web client already running on port $WebPort."
}

Start-Sleep -Milliseconds 800

Write-Host ""
Write-Host "Agent Lab status:"
Write-Host "Web client:   http://127.0.0.1:$WebPort"
Write-Host "Save tool:    http://127.0.0.1:$ToolPort/health"
Write-Host "Notes folder: $NotesDir"
Write-Host ""
Write-Host "Run .\status-agent-lab.ps1 to inspect ports."
Write-Host "Run .\stop-agent-lab.ps1 to stop local services."
