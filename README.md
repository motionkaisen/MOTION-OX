# Motion-Ox

Motion-Ox is a Python coding assistant with a terminal interface and a Windows desktop chat app. It can use Gemini or a local Ollama model.

## To Download (Quick run with PowerShell)

First install Python 3.10 or newer. Then open PowerShell and paste:

```powershell
cd $HOME
Invoke-WebRequest https://github.com/motionkaisen/MOTION-OX/archive/refs/heads/main.zip -OutFile motionox.zip
Expand-Archive motionox.zip -DestinationPath . -Force
cd MOTION-OX-main
py -m pip install -r requirements.txt
py motion_ox_desktop.py
```

## Run the desktop app from source

1. Install Python 3.10 or newer.
2. Install the packages: `py -m pip install -r requirements.txt`
3. Run: `py motion_ox_desktop.py`
4. Open **Settings** to choose Gemini or Ollama and select a workspace.

For Gemini, enter an API key in the app's Settings. For Ollama, start Ollama and select an installed model, such as `qwen2.5-coder:3b`.

## Chat history

The desktop app automatically saves conversations to `motion_ox_chats.json` beside the app. Use the **Recent** list to reopen chats. The history stays on this PC and is excluded from Git commits.

## Build the Windows app

**Note:** these steps need a D: drive.

With the requirements and PyInstaller installed, run:

```powershell
New-Item -ItemType Directory -Force D:\Motion-Ox\Temp | Out-Null
py -m PyInstaller --noconfirm --onefile --windowed --name Motion-Ox-ChatFix --runtime-tmpdir "D:\Motion-Ox\Temp" --add-data "Motion-Ox.py;." --add-data "motion-ox-brand.png;." motion_ox_desktop.py
```

The executable is written to `dist\Motion-Ox-ChatFix.exe`.

## Install on Windows

Run `Install-Motion-Ox.ps1` from PowerShell in the project folder. It copies the executable from `dist`, creates the D: workspace and shortcuts, and sets Ollama's model folder to `D:\OllamaModels`.

## Files

- `Motion-Ox.py`: terminal agent, provider backends, and workspace tools.
- `motion_ox_desktop.py`: Qt desktop interface, saved chat history, and opening animation.
- `motion-ox-brand.png`: current logo used by the app and intro.
- `Motion-Ox-ChatFix.spec`: PyInstaller build configuration.
- `Install-Motion-Ox.ps1`: Windows install and shortcut setup.
