$ErrorActionPreference = "Stop"

$Ports = @(8787, 8790)

foreach ($port in $Ports) {
    $listeners = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue

    if (-not $listeners) {
        Write-Host "Port ${port}: stopped"
        continue
    }

    foreach ($listener in $listeners) {
        $process = Get-Process -Id $listener.OwningProcess -ErrorAction SilentlyContinue
        $processName = if ($process) { $process.ProcessName } else { "unknown" }
        Write-Host "Port ${port}: running, pid=$($listener.OwningProcess), process=$processName"
    }
}

try {
    $health = Invoke-RestMethod -Uri "http://127.0.0.1:8790/health" -Method Get -TimeoutSec 2
    Write-Host "Save tool health: $($health.ok)"
} catch {
    Write-Host "Save tool health: unavailable"
}
