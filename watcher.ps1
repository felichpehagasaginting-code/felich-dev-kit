param(
    [Parameter(Position = 0)]
    [ValidateSet("install", "start", "stop", "status", "uninstall")]
    [string]$Action = "status"
)

$TaskName = "FelichKitWatcher"
$RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$WatcherScript = Join-Path $RootDir "watch_projects.py"

function Get-PythonW {
    $cmd = Get-Command pythonw.exe -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($cmd) { return $cmd.Source }
    $py = Get-Command python.exe -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($py) {
        $candidate = Join-Path (Split-Path -Parent $py.Source) "pythonw.exe"
        if (Test-Path $candidate) { return $candidate }
        return $py.Source
    }
    throw "pythonw.exe / python.exe tidak ditemukan di PATH."
}

function Stop-WatcherProcess {
    $procs = Get-CimInstance Win32_Process -Filter "Name = 'pythonw.exe' OR Name = 'python.exe'" -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -like "*watch_projects.py*" }
    foreach ($p in $procs) {
        Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue
    }
}

switch ($Action) {
    "install" {
        $pythonw = Get-PythonW
        $actionObj = New-ScheduledTaskAction -Execute $pythonw -Argument "`"$WatcherScript`"" -WorkingDirectory $RootDir
        $triggerObj = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
        $settingsObj = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Days 0) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)
        Register-ScheduledTask -TaskName $TaskName -Action $actionObj -Trigger $triggerObj -Settings $settingsObj -Description "Auto-install felich-kit into new folders in F:\Projects" -Force | Out-Null
        Stop-WatcherProcess
        Start-ScheduledTask -TaskName $TaskName
        Write-Host "FelichKitWatcher terpasang dan aktif di background."
    }
    "start" {
        $task = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
        if ($task) {
            Start-ScheduledTask -TaskName $TaskName
            Write-Host "FelichKitWatcher dijalankan."
        } else {
            $pythonw = Get-PythonW
            Start-Process -FilePath $pythonw -ArgumentList "`"$WatcherScript`"" -WorkingDirectory $RootDir -WindowStyle Hidden
            Write-Host "FelichKitWatcher dijalankan langsung (tanpa scheduled task)."
        }
    }
    "stop" {
        $task = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
        if ($task) {
            Stop-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
        }
        Stop-WatcherProcess
        Write-Host "FelichKitWatcher dihentikan."
    }
    "status" {
        $task = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
        $procs = Get-CimInstance Win32_Process -Filter "Name = 'pythonw.exe' OR Name = 'python.exe'" -ErrorAction SilentlyContinue |
            Where-Object { $_.CommandLine -like "*watch_projects.py*" }
        Write-Host "Scheduled Task : $(if ($task) { $task.State } else { 'Belum terpasang' })"
        Write-Host "Running Process: $(if ($procs) { ($procs.ProcessId -join ', ') } else { 'Tidak berjalan' })"
    }
    "uninstall" {
        Stop-WatcherProcess
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
        Write-Host "FelichKitWatcher dihapus dan dihentikan."
    }
}
