# main.py

import customtkinter as ctk
from app import LogisticaApp


def main():
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    root = ctk.CTk()
    root.title("Sistema de Optimización Logística")
    
    # Maximizar DESPUÉS de que todo se construya
    app = LogisticaApp(root)
    
    # Ahora maximizar
    root.state("zoomed")
    
    # Evitar que se encoja
    root.update_idletasks()
    root.minsize(root.winfo_width(), root.winfo_height())
    
    root.mainloop()


if __name__ == "__main__":
    main()