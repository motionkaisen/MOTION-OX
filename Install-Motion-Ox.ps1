$ErrorActionPreference = 'Stop'
$source = Join-Path $PSScriptRoot 'dist\MOTION-OX.exe'
if (-not (Test-Path -LiteralPath $source -PathType Leaf)) {
    throw "Motion-Ox executable not found: $source"
}
$iconSource = Join-Path $PSScriptRoot 'motion-ox-icon.ico'
if (-not (Test-Path -LiteralPath $iconSource -PathType Leaf)) {
    throw "Motion-Ox icon not found: $iconSource"
}

$localAppData = [Environment]::GetFolderPath('LocalApplicationData')
if (-not $localAppData) {
    throw 'Could not find the Local AppData folder for this user.'
}
$installRoot = Join-Path $localAppData 'Motion-Ox'
$null = New-Item -ItemType Directory -Path $installRoot -Force
$appPath = Join-Path $installRoot 'MOTION-OX.exe'
Copy-Item -LiteralPath $source -Destination $appPath -Force
$iconPath = Join-Path $installRoot 'motion-ox-icon.ico'
Copy-Item -LiteralPath $iconSource -Destination $iconPath -Force
$oldAppPath = Join-Path $installRoot 'Motion-Ox-ChatFix.exe'
if (Test-Path -LiteralPath $oldAppPath) { Remove-Item -LiteralPath $oldAppPath -Force }

$workspace = Join-Path $installRoot 'Workspace'
$null = New-Item -ItemType Directory -Path $workspace -Force

$shell = New-Object -ComObject WScript.Shell
$desktopShortcut = $shell.CreateShortcut((Join-Path $installRoot 'MOTION-OX.lnk'))
$desktopShortcut.TargetPath = $appPath
$desktopShortcut.WorkingDirectory = $workspace
$desktopShortcut.Description = 'Motion-Ox AI coding assistant'
$desktopShortcut.IconLocation = "$iconPath,0"
$desktopShortcut.Save()

$desktopFolder = [Environment]::GetFolderPath('Desktop')
if (-not $desktopFolder -or -not (Test-Path -LiteralPath $desktopFolder)) {
    $desktopFolder = Join-Path $env:USERPROFILE 'OneDrive\Desktop'
}
if (-not (Test-Path -LiteralPath $desktopFolder)) {
    $desktopFolder = Join-Path $env:USERPROFILE 'Desktop'
}
$null = New-Item -ItemType Directory -Path $desktopFolder -Force
$desktopLinkPath = Join-Path $desktopFolder 'MOTION-OX.lnk'
$desktopLink = $shell.CreateShortcut($desktopLinkPath)
$desktopLink.TargetPath = $appPath
$desktopLink.WorkingDirectory = $workspace
$desktopLink.Description = 'Motion-Ox AI coding assistant'
$desktopLink.IconLocation = "$iconPath,0"
$desktopLink.Save()

$startMenu = Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs\Motion-Ox'
$null = New-Item -ItemType Directory -Path $startMenu -Force
$startShortcut = $shell.CreateShortcut((Join-Path $startMenu 'MOTION-OX.lnk'))
$startShortcut.TargetPath = $appPath
$startShortcut.WorkingDirectory = $workspace
$startShortcut.Description = 'Motion-Ox AI coding assistant'
$startShortcut.IconLocation = "$iconPath,0"
$startShortcut.Save()

Write-Output "Installed Motion-Ox at $appPath"
Write-Output "Shortcut created at $(Join-Path $installRoot 'MOTION-OX.lnk')"
Write-Output "Desktop shortcut created at $desktopLinkPath"
Write-Output 'Start Menu shortcut created; search Windows for Motion-Ox.'
Write-Output 'To pin it, open Motion-Ox, right-click its taskbar icon, and choose Pin to taskbar.'
$configureOllamaModels = Read-Host 'Set OLLAMA_MODELS to a Motion-Ox folder? (y/N)'
if ($configureOllamaModels -match '(?i)^y(es)?$') {
    $modelPath = Join-Path $installRoot 'OllamaModels'
    $null = New-Item -ItemType Directory -Path $modelPath -Force
    [Environment]::SetEnvironmentVariable('OLLAMA_MODELS', $modelPath, 'User')
    Write-Output "OLLAMA_MODELS set to $modelPath. Restart Ollama before downloading models."
}
