$ErrorActionPreference = "Stop"
$src = Split-Path -Parent $MyInvocation.MyCommand.Path
$mainPy = Join-Path $src "main.py"
$bat = Join-Path $src "launch.bat"
$desktop = [Environment]::GetFolderPath("Desktop")
$shortcutPath = Join-Path $desktop "Whisper Overlay.lnk"

$WScriptShell = New-Object -ComObject WScript.Shell
$shortcut = $WScriptShell.CreateShortcut($shortcutPath)
$shortcut.TargetPath = "cmd.exe"
$shortcut.Arguments = "/c `"$bat`""
$shortcut.WorkingDirectory = $src
$shortcut.Description = "Whisper Voice-to-Text Overlay"
$shortcut.Save()

$regPath = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run"
$regVal = "WhisperOverlay"
if (!(Test-Path $regPath)) { New-Item -Path $regPath -Force | Out-Null }
Set-ItemProperty -Path $regPath -Name $regVal -Value "`"$bat`""
Write-Host "[OK] Shortcut created on Desktop"
Write-Host "[OK] Added to Windows startup"
