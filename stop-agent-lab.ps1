$ErrorActionPreference = "Stop"

$Ports = @(8787, 8790)

foreach ($port in $Ports) {
    $listeners = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue

    if (-not $listeners) {
        Write-Host "Port $port is not running."
        continue
    }

    foreach ($listener in $listeners) {
        $pidToStop = $listener.OwningProcess
        $process = Get-Process -Id $pidToStop -ErrorAction SilentlyContinue

        if (-not $process) {
            Write-Host "Port $port has no active process."
            continue
        }

        Stop-Process -Id $pidToStop -Force
        Write-Host "Stopped port $port process $pidToStop ($($process.ProcessName))."
    }
}
