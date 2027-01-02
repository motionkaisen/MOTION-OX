# Motion-Ox

Motion-Ox gives you access to a proper Coding AI that works with local **Ollama** models and **Gemini** API keys (plus **OpenAI**, **NVIDIA NIM**, and an offline tool fallback). It has a terminal interface and a Windows desktop chat app, and it works across **any drive or folder (`C:\`, `D:\`, `E:\`, etc.)**.

The desktop app also has an animated **Tutor** mode that teaches coding step by step, and permission switches for files, internet, and PC control.

## Features

- **Workspace permissions:** File access is off by default. Turn it on in Settings to let MOTION-OX read files and use attachments. Access across all drives is off by default.
- **Multiple AI backends:**
  - **Ollama (local):** Auto-detects running Ollama at `127.0.0.1:11434` and prefers installed coder models such as `qwen2.5-coder:3b`.
  - **Gemini:** Defaults to `gemini-2.5-flash` with API key persistence.
  - **OpenAI:** Defaults to `gpt-4.1-mini` with API key persistence.
  - **NVIDIA NIM:** OpenAI-compatible NVIDIA API; defaults to `nvidia/nemotron-3-ultra-550b-a55b`.
  - **Offline fallback:** Built-in workspace tools still work without an API key or Ollama.
- **Agentic workspace tools:** `list_files`, `read_file`, `search_code` (skips heavy/system folders like `Windows`, `WinSxS`, `node_modules`, `.git`, `.venv`), `write_file`, and `run_command`.
- **File and action permissions:** File access, command execution, and Excel automation are off by default. Actions ask for confirmation unless you turn on auto-approve, which displays a warning.
- **Windows command containment:** approved commands run inside a Windows Job Object that tracks the process and spawned children and terminates them on timeout or close. This is process containment, not a full filesystem or network sandbox.
- **Persistent chat history:** Conversations are saved beside the app. On Windows, chat history is encrypted with Windows DPAPI for the current Windows user.
- **Chat controls:** Rename or delete a chat from its `⋯` menu in the Recent list.
- **Attach images and files:** Click **Attach** to add images (PNG, JPG, WebP, GIF) or text files (`.py`, `.txt`, `.md`, `.json`, `.csv`, and more). Images go to vision models (OpenAI, Gemini, or an Ollama vision model). Text files are added to your question. Click a chip to remove an attachment.
- **Web search:** Internet access is off by default. After enabling it in Settings, turn on **Search web** to search DuckDuckGo before an answer. Search queries go to DuckDuckGo and results go to the selected AI provider.
- **Tutor mode with animated lessons:** Turn on **Tutor** to learn coding like a class. The AI teaches step by step with simple words, examples, and short code. The app turns the answer into an animated lesson card above the message box: a moving code illustration or a free photo from Wikimedia Commons, step title, easy text, code sample, step dots, and **Back** / **Next** buttons. It uses a photo when **internet access** is on and draws the animation locally when it is off.
- **Permission controls:** In **Settings**, **Local-only mode** is on by default and blocks cloud AI, web search, lesson photos, voice transcription, and Fish Audio speech. File access, internet access, and PC control also start off. Cloud AI requests, voice recordings, and Fish Audio speech each require confirmation before data is sent.
- **Voice input:** Click **Voice**, speak, then click **Stop voice**. Before recording, the app asks permission to upload audio to Gemini, OpenAI, or Fish Audio for transcription. Choose the voice service, model, and Fish Audio key in **Settings**. Default models are `whisper-1` for OpenAI, the chat model for Gemini, and `transcribe-2-pro` for Fish Audio. Fish Audio also accepts `transcribe-1-pro` and `transcribe-1`.
- **Live streaming replies:** The answer appears as the AI writes it, for OpenAI, NVIDIA, Gemini, and Ollama. Each reply is formatted: bold text, lists, inline code, links, and code blocks with a language label.
- **Thinking row:** While the AI works, a **Thinking** row shows animated dots and a timer. When the AI uses a tool, the row changes to the tool action, such as *Reading file* or *Running command*.
- **Stop button:** During a reply, the Send button becomes a **Stop** button. Click it to stop the answer and keep the text that already arrived.
- **Modern chat layout:** Dark theme, full-width chat column, user bubbles on the right, AI replies on the left with the logo, and a message box that grows as you type.
- **Welcome screen:** A start screen with four clickable suggestion cards: *Explain my code*, *Find a bug*, *List my files*, and *Create an Excel chart*.
- **Provider labels:** The header identifies the selected provider with its MOTION-OX label: Thunder.1 (OpenAI), shadow.2 (NVIDIA), light.3 (Gemini), or builder.4 (Ollama).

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
   - Choose **Gemini**, **OpenAI**, **NVIDIA**, or **Ollama** and set the model name.
   - Turn off **Local-only mode** to use Gemini, OpenAI, or NVIDIA. The app asks before each cloud request, including attached content.
   - Enter your API key if using Gemini, OpenAI, NVIDIA, or Fish Audio. On Windows, saved API keys are protected with Windows DPAPI.
   - Set **Voice input** to **Gemini**, **OpenAI**, or **Fish Audio**. Paste your Fish Audio key in **Fish Audio API key (voice)**. Change **Voice model** to use another transcription model.
   - Set **Speech model (Fish TTS)** (default `s3-pro`) and **Speech voice id (optional)** for reading answers aloud. The voice id is a voice model id from fish.audio; empty uses the default voice. Do not use `s3-pro-free` for Speak: it is very slow and can take about one minute before the audio starts.
   - Pick any workspace folder on `C:`, `D:`, or another drive.
   - File access, internet access, PC control, and access across all drives are off by default. Turning off file access also blocks command execution.
   - **Auto-approve** is off by default. Turning it on displays a warning because it skips action confirmations.
   - Turn on internet access to use web search or lesson photos. Local-only mode turns internet access off.
   - Use **Clear saved chats and API keys** to remove chat history and app-saved API keys. It does not delete credentials configured in Windows environment variables.

For Ollama, start Ollama locally and select an installed model such as `qwen2.5-coder:3b`. When running the frozen Windows app, MOTION-OX looks for an installed Python interpreter to run `.py` files. Install Python if none is found.

## Desktop interface

The desktop app has a dark, modern layout:

- **Sidebar:** The MOTION-OX logo, a **New chat** button, the **Recent** chat list, **Settings**, and the workspace name.
- **Top bar:** The chat title, the provider badge, and the status text (Ready, Thinking…, Generating…, Stopped).
- **Chat area:** Your messages sit in bubbles on the right. AI replies sit on the left with the logo. Replies stream in live, and tool steps update the **Thinking** row (for example, *Reading file…*, *Running command…*).
- **Message box:** Type a message and press **Enter** to send. Press **Shift+Enter** for a new line. The box grows up to a fixed height as you type.
- **Send / Stop button:** The orange **↑** button sends the message. While the AI answers, it becomes a **■** button that stops the reply.
- **Thinking row:** Shows animated dots and a timer while the AI thinks. It hides as soon as the answer starts to stream in.
- **Speak (text to speech):** Turn on **Speak** to hear AI replies with Fish Audio. The app asks before sending reply text to Fish Audio text-to-speech (`POST https://api.fish.audio/v1/tts`, default model `s3-pro`) and plays the audio answer on your speakers. It uses your Fish Audio key from Settings. Click **Speak** again to turn it off and stop the audio. Code blocks are read as "Code block."
- **Attach, Search web, Voice, Speak, Tutor buttons:** They sit below the message box. **Attach** opens the file picker. **Search web** is a toggle; it stays on when orange. **Voice** starts and stops microphone recording. **Tutor** turns lessons on and off. All buttons are available from the first day.
- **Lesson card:** With **Tutor** on, each answer opens a lesson card above the message box. It has an animated illustration (or photo), the current step, a code box, step dots, and **Back** / **Next** buttons. **Done ✓** closes it.
- **Attachment chips:** Each image or file you add shows as a small chip above the message box. Click the chip to remove it.

The terminal version (`Motion-Ox.py`) sends the full reply at once. Live streaming is for the desktop app.

## Terminal commands (`Motion-Ox.py`)

Run `py Motion-Ox.py` to use the terminal agent. Built-in commands:

- `/drives` — list available drives (`C:\`, `D:\`, etc.)
- `/all-drives` — toggle file access outside the selected workspace (off by default)
- `/pc` — toggle permission to run commands on this PC (off by default)
- `/cd <path>` — switch workspace to any folder on any drive
- `/ls [dir]` — list files
- `/read <file> [start] [end]` — read file with line numbers
- `/search <text>` — search code (skips system/build folders)
- `/run <command>` — execute a shell or Python command
- `/key openai <KEY>` or `/key gemini <KEY>` — set an API key (stored with Windows DPAPI on Windows)
- `/key nvidia <KEY>` — set an NVIDIA NIM API key
- `/model <name>` — switch model
- `/clear` — clear chat history
- `/quit` — exit

## Privacy and saved data

The desktop app stores chat history in `motion_ox_chats.json`, preferences in `.motion_ox_desktop.json`, and provider settings in `.motion_ox_config.json` beside the app. On Windows, chats and saved API keys are encrypted with DPAPI and can be opened only by the same Windows user account. API keys are not saved on non-Windows systems; Fish Audio keys work only for the current session there. Chat history on other systems is stored as JSON.

Local-only mode stops MOTION-OX's cloud AI, voice, web-search, and photo features from sending data. It is not an operating-system firewall: it does not control other programs or prevent the computer from accessing the internet. Turning local-only mode off allows cloud features, but the desktop app asks before sending each chat, recording, or spoken reply.

## Build and install the Windows app

With Python, the requirements, and PyInstaller installed, run:

```powershell
py -m PyInstaller --noconfirm Motion-Ox.spec
.\Install-Motion-Ox.ps1
```

This builds and installs `MOTION-OX.exe` in `%LOCALAPPDATA%\Motion-Ox`. The installer creates **MOTION-OX** desktop and Start Menu shortcuts. It asks before setting `OLLAMA_MODELS`; answering No leaves your Ollama setting unchanged. To pin the app to the taskbar, open it, right-click its taskbar icon, and choose **Pin to taskbar**.

## Files

- `Motion-Ox.py`: terminal agent, provider backends (with streaming and cancel support for the desktop app), multi-drive tools, and confirmation flow.
- `motion_ox_desktop.py`: PySide6 desktop interface with streaming chat, Thinking row, Stop button, settings dialog, saved chat history, and opening animation.
- `motion-ox-brand.png`: full logo used in the app intro.
- `motion-ox-icon.png`: emblem icon shown by the app window.
- `motion-ox-icon.ico`: emblem icon embedded in the executable and used by shortcuts.
- `Motion-Ox.spec`: PyInstaller build configuration for `MOTION-OX.exe`.
- `Install-Motion-Ox.ps1`: Windows install and shortcut setup.
