# Motion-Ox

Motion-Ox is a Python coding assistant with a terminal interface and a Windows desktop chat app. It works across **any drive or folder (`C:\`, `D:\`, `E:\`, etc.)** and supports **Gemini**, **OpenAI**, and local **Ollama** models (plus an offline tool fallback).

## Demo

Watch Motion-Ox in action right here (no download required):

https://github.com/user-attachments/assets/9704b823-f626-4d40-8a8e-b9587a0a5c08

## Excel support

Motion-OX can open an unsaved, formatted Excel workbook with a chart when you explicitly ask for a spreadsheet. Excel must be installed on Windows. Close the workbook without saving to discard it. Spreadsheet creation uses its own confirmation and does not depend on the 25-second shell-command limit.

Gemini and OpenAI requests now allow up to 120 seconds before reporting a timeout. A timeout can still indicate a slow or unreachable API/model, so retry after checking the selected model and connection.

## Features

- **Multi-drive support:** Browse, read, search, write, and run code on `C:`, `D:`, or any mounted drive (can be toggled off in Settings to lock tools inside your selected workspace).
- **Multiple AI backends:**
  - **Ollama (local):** Auto-detects running Ollama at `127.0.0.1:11434` and prefers installed coder models such as `qwen2.5-coder:3b`.
  - **Gemini:** Defaults to `gemini-2.5-flash` with API key persistence.
  - **OpenAI:** Defaults to `gpt-4.1-mini` with API key persistence.
  - **Offline fallback:** Built-in workspace tools still work without an API key or Ollama.
- **Agentic workspace tools:** `list_files`, `read_file`, `search_code` (skips heavy/system folders like `Windows`, `WinSxS`, `node_modules`, `.git`, `.venv`), `write_file`, and `run_command`.
- **Safe desktop approvals:** Auto-approve is off by default. Toggle **Auto-approve file writes & commands** in Settings; when disabled, the desktop app shows a confirmation dialog instead of blocking on terminal input.
- **Persistent chat history:** Automatically saves conversations to `motion_ox_chats.json` beside the app.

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
4. Open **Settings** to:
   - Choose **Gemini**, **OpenAI**, or **Ollama** and set the model name.
   - Enter your API key (saved locally to `.motion_ox_config.json`) if using Gemini or OpenAI.
   - Pick any workspace folder on `C:`, `D:`, or another drive.
   - Toggle **Auto-approve file writes & commands** and **Allow access across all drives (C:, D:, etc.)**.

For Ollama, start Ollama locally and select an installed model such as `qwen2.5-coder:3b`.

## Terminal commands (`Motion-Ox.py`)

Run `py Motion-Ox.py` to use the terminal agent. Built-in commands:

- `/drives` — list available drives (`C:\`, `D:\`, etc.)
- `/cd <path>` — switch workspace to any folder on any drive
- `/ls [dir]` — list files
- `/read <file> [start] [end]` — read file with line numbers
- `/search <text>` — search code (skips system/build folders)
- `/run <command>` — execute a shell or Python command
- `/key openai <KEY>` or `/key gemini <KEY>` — save an API key
- `/model <name>` — switch model
- `/auto` — toggle auto-approve for edits & commands
