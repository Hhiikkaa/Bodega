# ui/orders_tab.py

import customtkinter as ctk
from config.settings import COLORS, FONTS


class OrdersTab:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app

        self.frame = ctk.CTkFrame(parent, fg_color=COLORS["bg"])
        self.frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Título
        title = ctk.CTkLabel(
            self.frame,
            text="Historial de Pedidos",
            font=FONTS["subtitle"],
            text_color=COLORS["accent"]
        )
        title.pack(anchor="w", pady=(0, 10))

        # Contador
        self.lbl_count = ctk.CTkLabel(
            self.frame,
            text="0 registros",
            font=FONTS["body"],
            text_color=COLORS["text_muted"]
        )
        self.lbl_count.pack(anchor="e", pady=(0, 5))

        # Tabla
        self.table_frame = ctk.CTkFrame(self.frame, fg_color=COLORS["surface"])
        self.table_frame.pack(fill="both", expand=True)

        self.text_table = ctk.CTkTextbox(
            self.table_frame,
            font=FONTS["mono"],
            fg_color=COLORS["surface"],
            text_color=COLORS["text"],
            border_width=0,
            wrap="none"
        )
        self.text_table.pack(fill="both", expand=True, padx=5, pady=5)

        self.text_table.tag_config("header", foreground=COLORS["accent"])

        self.df_actual = None

    def cargar_datos(self, df):
        """Carga los pedidos en la tabla."""
        self.df_actual = df
        self.mostrar_tabla(df)

    def mostrar_tabla(self, df):
        """Muestra el DataFrame en la tabla."""
        self.text_table.delete("1.0", "end")

        if df is None or len(df) == 0:
            self.lbl_count.configure(text="0 registros")
            return

        # Header
        header = f"{'ID Pedido':<<14} {'Fecha':<<12} {'SKU':<<12} {'Cantidad':<<10}\n"
        self.text_table.insert("end", header, "header")
        self.text_table.insert("end", "-" * 55 + "\n", "header")

        # Filas (máximo 500)
        for _, row in df.head(500).iterrows():
            id_ped = str(row['ID_Pedido'])[:13]
            fecha = str(row['Fecha'])[:11]
            sku = str(row['SKU'])[:11]
            cant = str(row['Cantidad_Solicitada'])[:9]

            line = f"{id_ped:<14} {fecha:<12} {sku:<12} {cant:<10}\n"
            self.text_table.insert("end", line)

        self.lbl_count.configure(text=f"{len(df)} registros (mostrando {min(len(df), 500)})")