# ui/logs_tab.py

import customtkinter as ctk
from datetime import datetime
from config.settings import COLORS, FONTS


class LogsTab:
    def __init__(self, parent):
        self.textbox = ctk.CTkTextbox(
            parent,
            font=("Consolas", 10),
            fg_color="#181825",
            text_color="#cdd6f4",
            border_width=0,
            wrap="word"
        )
        self.textbox.pack(fill="both", expand=True, padx=10, pady=10)

        # Solo foreground, sin font
        self.textbox.tag_config("info", foreground="#89b4fa")
        self.textbox.tag_config("success", foreground="#a6e3a1")
        self.textbox.tag_config("warning", foreground="#fab387")
        self.textbox.tag_config("error", foreground="#f38ba8")
        self.textbox.tag_config("title", foreground="#cba6f7")  # ← sin font

        self.log("Sistema listo. Presione un botón para comenzar.", "info")

    def log(self, message, level="info"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.textbox.insert("end", f"[{timestamp}] ", "info")
        self.textbox.insert("end", f"{message}\n", level)
        self.textbox.see("end")