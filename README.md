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
2. Install the packages: `py -m pip install -r requirements.txt`.
3. Run: `py motion_ox_desktop.py`.
4. Open **Settings** to choose Gemini or Ollama and select a workspace.

For Gemini, enter an API key in the app's Settings. For Ollama, start Ollama and select an installed model, such as `qwen2.5-coder:3b`.

## Chat history

The desktop app automatically saves conversations to `motion_ox_chats.json` beside the app. Use the **Recent** list to reopen chats. The history stays on this PC and is excluded from Git commits.

## Build and install the Windows app

With Python, the requirements, and PyInstaller installed, run:

```powershell
py -m PyInstaller --noconfirm Motion-Ox.spec
.\Install-Motion-Ox.ps1
```

This builds and installs the app as `D:\Motion-Ox\MOTION-OX.exe`, with the Motion-Ox logo as its Windows app icon. The installer creates **MOTION-OX** desktop and Start Menu shortcuts. To pin it to the taskbar, open the app, right-click its taskbar icon, and choose **Pin to taskbar**.

## Files

- `Motion-Ox.py`: terminal agent, provider backends, and workspace tools.
- `motion_ox_desktop.py`: Qt desktop interface, saved chat history, and opening animation.
- `motion-ox-brand.png`: current full logo used in the app intro.
- `motion-ox-icon.png`: emblem icon shown by the app window.
- `motion-ox-icon.ico`: emblem icon embedded in the executable and used by shortcuts.
- `Motion-Ox.spec`: canonical build configuration for `MOTION-OX.exe`.
- `Install-Motion-Ox.ps1`: Windows install and shortcut setup.


