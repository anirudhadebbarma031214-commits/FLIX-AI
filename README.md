# FLIX AI

A beginner-friendly Windows 11 desktop assistant with a JARVIS-inspired dark interface.

## Version 1 features
- Text chat interface (no microphone required)
- Opens Chrome, Notepad, Calculator and File Explorer
- Opens YouTube, Google, Gmail and GitHub
- Google web search
- Current time and date
- CPU, RAM and system-drive monitoring
- Optional spoken replies using an installed Windows voice
- Optional local AI chat through Ollama (no paid API key)

## Run from source
1. Install Python 3.12 for Windows.
2. Open a terminal in this folder.
3. Run: `py -m pip install -r requirements.txt`
4. Run: `py main.py`

## Optional local AI chat
1. Install Ollama from https://ollama.com/
2. Open a terminal and run: `ollama run llama3.2:3b`
3. Keep Ollama running, then launch FLIX.
4. FLIX will send chat messages to the local Ollama service at `http://localhost:11434`.

The model download requires an internet connection and disk space. Performance depends on your PC.

## Download the Windows EXE
Open the repository's **Actions** tab, select **Build FLIX AI for Windows**, and run the workflow with **Run workflow**. When it completes, open the run and download the `FLIX-Windows` artifact. Extract it and double-click `FLIX.exe`.

## Privacy and safety
- FLIX does not require microphone access.
- PC commands are limited to the shortcuts listed in the app.
- Optional Ollama chat runs locally on your PC.
- The built-in web search opens Google in your browser.
