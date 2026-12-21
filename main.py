import json
import os
import platform
import subprocess
import threading
import tkinter as tk
import urllib.request
import webbrowser
from datetime import datetime
from urllib.parse import quote_plus

try:
    import psutil
except ImportError:
    psutil = None

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None

BG = "#070B14"
PANEL = "#0D1726"
PANEL2 = "#132238"
CYAN = "#45DDF5"
WHITE = "#EAF7FF"
MUTED = "#8CA6B8"
GREEN = "#6BE6AE"


class FlixAssistant:
    def __init__(self, root):
        self.root = root
        self.root.title("FLIX AI | Personal PC Assistant")
        self.root.geometry("940x700")
        self.root.minsize(720, 560)
        self.root.configure(bg=BG)
        self.speaker = None
        self.voice_enabled = tk.BooleanVar(value=False)
        self._init_speaker()
        self._build_ui()
        self.add_message("FLIX", "Hello! I'm FLIX. Type a message below. I can chat, open apps and websites, search the web, and check your PC.")
        self.set_status("TEXT CHAT READY")

    def _init_speaker(self):
        if pyttsx3:
            try:
                self.speaker = pyttsx3.init("sapi5")
                self.speaker.setProperty("rate", 175)
                voices = self.speaker.getProperty("voices")
                for voice in voices:
                    label = (voice.name + " " + voice.id).lower()
                    if "male" in label or "david" in label or "mark" in label:
                        self.speaker.setProperty("voice", voice.id)
                        break
            except Exception:
                self.speaker = None

    def _build_ui(self):
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=24, pady=(20, 12))
        tk.Label(header, text="FLIX", bg=BG, fg=CYAN,
                 font=("Segoe UI", 30, "bold")).pack(side="left")
        tk.Label(header, text="PERSONAL AI  /  WINDOWS EDITION",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9, "bold")
                 ).pack(side="left", padx=14, pady=(14, 0))
        self.status = tk.Label(header, text="STARTING", bg=BG, fg=GREEN,
                               font=("Segoe UI", 9, "bold"))
        self.status.pack(side="right", pady=(14, 0))

        tk.Frame(self.root, bg=CYAN, height=1).pack(fill="x", padx=24, pady=(0, 16))

        hero = tk.Frame(self.root, bg=BG)
        hero.pack(fill="x", padx=24, pady=(0, 12))
        tk.Label(hero, text="◉", bg=BG, fg=CYAN,
                 font=("Segoe UI Symbol", 35)).pack(side="left", padx=(4, 14))
        intro = tk.Frame(hero, bg=BG)
        intro.pack(side="left", fill="x")
        tk.Label(intro, text="GOOD TO SEE YOU.", bg=BG, fg=WHITE,
                 font=("Segoe UI", 14, "bold")).pack(anchor="w")
        tk.Label(intro, text="Your PC assistant is ready for typed commands.",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 0))

        chat_frame = tk.Frame(self.root, bg=PANEL, highlightthickness=1,
                              highlightbackground="#1A3046")
        chat_frame.pack(fill="both", expand=True, padx=24, pady=4)
        self.chat = tk.Text(chat_frame, bg=PANEL, fg=WHITE, relief="flat",
                            font=("Segoe UI", 10), wrap="word", padx=16,
                            pady=14, state="disabled", spacing1=4, spacing3=8)
        scrollbar = tk.Scrollbar(chat_frame, command=self.chat.yview)
        self.chat.configure(yscrollcommand=scrollbar.set)
        self.chat.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.chat.tag_configure("flix", foreground=GREEN, font=("Segoe UI", 9, "bold"))
        self.chat.tag_configure("you", foreground=CYAN, font=("Segoe UI", 9, "bold"))
        self.chat.tag_configure("body", foreground=WHITE)

        bottom = tk.Frame(self.root, bg=BG)
        bottom.pack(fill="x", padx=24, pady=(14, 20))
        self.entry = tk.Entry(bottom, bg=PANEL2, fg=WHITE, insertbackground=CYAN,
                              relief="flat", font=("Segoe UI", 11))
        self.entry.pack(side="left", fill="x", expand=True, ipady=12, padx=(0, 9))
        self.entry.bind("<Return>", lambda event: self.send_message())
        self.entry.focus_set()
        tk.Button(bottom, text="SEND  ➤", command=self.send_message,
                  bg=CYAN, fg="#041018", activebackground="#9AF0FF",
                  relief="flat", cursor="hand2",
                  font=("Segoe UI", 9, "bold"), padx=18, pady=11).pack(side="right")

        options = tk.Frame(self.root, bg=BG)
        options.pack(fill="x", padx=24, pady=(0, 14))
        tk.Checkbutton(options, text="Read FLIX replies aloud (optional)",
                       variable=self.voice_enabled, bg=BG, fg=MUTED,
                       selectcolor=PANEL2, activebackground=BG,
                       activeforeground=WHITE, font=("Segoe UI", 9)
                       ).pack(side="left")
        tk.Label(options, text="Tip: type 'help' to see commands",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(side="right")

    def set_status(self, value):
        self.status.config(text=value)

    def add_message(self, who, message):
        self.chat.configure(state="normal")
        if who == "You":
            self.chat.insert("end", "YOU\n", "you")
        else:
            self.chat.insert("end", "FLIX\n", "flix")
        self.chat.insert("end", message + "\n\n", "body")
        self.chat.configure(state="disabled")
        self.chat.see("end")

    def say(self, message):
        self.add_message("FLIX", message)
        if self.voice_enabled.get() and self.speaker:
            threading.Thread(target=self._speak, args=(message,), daemon=True).start()

    def _speak(self, message):
        try:
            self.speaker.say(message)
            self.speaker.runAndWait()
        except Exception:
            pass

    def send_message(self):
        message = self.entry.get().strip()
        if not message:
            return
        self.entry.delete(0, "end")
        self.add_message("You", message)
        self.set_status("THINKING...")
        threading.Thread(target=self._handle_message, args=(message,), daemon=True).start()

    def _handle_message(self, message):
        try:
            answer = self.respond(message.strip())
        except Exception as exc:
            answer = "I hit a problem: " + str(exc)
        self.root.after(0, lambda: self.say(answer))
        self.root.after(0, lambda: self.set_status("SYSTEM READY"))

    def respond(self, message):
        text = message.lower().strip()

        # PC actions and commands are handled locally.
        if text in ("help", "commands", "what can you do"):
            return ("Here are my current commands:\n"
                    "• open chrome / notepad / calculator / file explorer\n"
                    "• open youtube / google / gmail\n"
                    "• search for [anything]\n"
                    "• what time is it? / what is today's date?\n"
                    "• system status\n"
                    "For open-ended AI chat, install Ollama and download a small model. "
                    "Then I can use its local chat API without a paid API key.")

        if "your name" in text or text == "who are you":
            return "I'm FLIX, your personal Windows assistant."

        if "time" in text:
            return "The current time is " + datetime.now().strftime("%I:%M %p") + "."

        if "date" in text or "today" in text and "date" in text:
            return "Today is " + datetime.now().strftime("%A, %d %B %Y") + "."

        if "system status" in text or "pc status" in text or "ram" in text or "cpu" in text:
            if psutil is None:
                return "System monitoring package is not installed yet. Rebuild after installing requirements."
            cpu = psutil.cpu_percent(interval=0.5)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage(os.path.abspath(os.sep))
            return (f"PC STATUS\nCPU usage: {cpu}%\n"
                    f"RAM usage: {memory.percent}% ({memory.used // (1024**3)} GB used of {memory.total // (1024**3)} GB)\n"
                    f"System drive usage: {disk.percent}%")

        if text.startswith("open "):
            target = text[5:].strip()
            apps = {
                "chrome": (["cmd", "/c", "start", "", "chrome"], "Chrome"),
                "notepad": (["notepad.exe"], "Notepad"),
                "calculator": (["calc.exe"], "Calculator"),
                "file explorer": (["explorer.exe"], "File Explorer"),
                "explorer": (["explorer.exe"], "File Explorer"),
            }
            if target in apps:
                try:
                    subprocess.Popen(apps[target][0], shell=False)
                    return "Opening " + apps[target][1] + "."
                except Exception:
                    if target == "chrome":
                        webbrowser.open("https://www.google.com")
                        return "I couldn't find Chrome as an installed app, so I opened Google in your default browser."
                    return "I couldn't open " + apps[target][1] + ". Is it installed?"
            sites = {
                "youtube": "https://www.youtube.com",
                "google": "https://www.google.com",
                "gmail": "https://mail.google.com",
                "github": "https://github.com",
            }
            if target in sites:
                webbrowser.open(sites[target])
                return "Opening " + target.title() + " in your browser."
            return "I don't have that app shortcut yet. Try Chrome, Notepad, Calculator, or File Explorer."

        if text.startswith("search for "):
            query = message[11:].strip()
            if query:
                webbrowser.open("https://www.google.com/search?q=" + quote_plus(query))
                return "I opened a Google search for: " + query
            return "Tell me what you want me to search for."

        if text in ("hi", "hello", "hey", "hey flix", "hello flix"):
            return "Hello! I'm online and ready. What would you like to do?"

        # Optional local AI: Ollama must be installed and running on this PC.
        try:
            payload = json.dumps({
                "model": "llama3.2:3b",
                "messages": [
                    {"role": "system", "content": "You are FLIX, a helpful, concise desktop AI assistant. Do not claim to perform actions unless a tool actually did them."},
                    {"role": "user", "content": message}
                ],
                "stream": False
            }).encode("utf-8")
            request = urllib.request.Request(
                "http://localhost:11434/api/chat", data=payload,
                headers={"Content-Type": "application/json"}, method="POST"
            )
            with urllib.request.urlopen(request, timeout=45) as response:
                result = json.loads(response.read().decode("utf-8"))
            reply = result.get("message", {}).get("content", "").strip()
            if reply:
                return reply
        except Exception:
            pass

        return ("I can handle PC commands and basic chat right now. For full AI conversations, "
                "install the free Ollama app and download the llama3.2:3b model. "
                "Then restart FLIX. You can also type 'help' to see what I can do.")

def main():
    root = tk.Tk()
    FlixAssistant(root)
    root.mainloop()

if __name__ == "__main__":
    main()
