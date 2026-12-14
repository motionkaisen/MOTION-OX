$ErrorActionPreference = 'Stop'
$source = Join-Path $PSScriptRoot 'dist\Motion-Ox-ChatFix.exe'
if (-not (Test-Path -LiteralPath $source -PathType Leaf)) {
    throw "Motion-Ox executable not found: $source"
}

$installRoot = 'D:\Motion-Ox'
$null = New-Item -ItemType Directory -Path $installRoot -Force
$appPath = Join-Path $installRoot 'Motion-Ox-ChatFix.exe'
Copy-Item -LiteralPath $source -Destination $appPath -Force

$workspace = Join-Path $installRoot 'Workspace'
$null = New-Item -ItemType Directory -Path $workspace -Force
$tempPath = Join-Path $installRoot 'Temp'
$null = New-Item -ItemType Directory -Path $tempPath -Force
$modelPath = 'D:\OllamaModels'
$null = New-Item -ItemType Directory -Path $modelPath -Force
[Environment]::SetEnvironmentVariable('OLLAMA_MODELS', $modelPath, 'User')

$shell = New-Object -ComObject WScript.Shell
$desktopShortcut = $shell.CreateShortcut((Join-Path $installRoot 'Motion-Ox.lnk'))
$desktopShortcut.TargetPath = $appPath
$desktopShortcut.WorkingDirectory = $workspace
$desktopShortcut.Description = 'Motion-Ox AI coding assistant'
$desktopShortcut.Save()

$startMenu = Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs\Motion-Ox'
$null = New-Item -ItemType Directory -Path $startMenu -Force
$startShortcut = $shell.CreateShortcut((Join-Path $startMenu 'Motion-Ox.lnk'))
$startShortcut.TargetPath = $appPath
$startShortcut.WorkingDirectory = $workspace
$startShortcut.Description = 'Motion-Ox AI coding assistant'
$startShortcut.Save()

Write-Output "Installed Motion-Ox at $appPath"
Write-Output "Shortcut created at $(Join-Path $installRoot 'Motion-Ox.lnk')"
Write-Output 'Start Menu shortcut created; search Windows for Motion-Ox.'
Write-Output "Ollama model folder set to $modelPath. Restart Ollama before downloading models."
