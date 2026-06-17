# ui/inventory_tab.py

import customtkinter as ctk
from config.settings import COLORS, FONTS, ABC_COLORS


class InventoryTab:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app

        self.frame = ctk.CTkFrame(parent, fg_color=COLORS["bg"])
        self.frame.pack(fill="both", expand=True, padx=10, pady=10)

        title = ctk.CTkLabel(
            self.frame,
            text="📦 Inventario de la Bodega",
            font=FONTS["subtitle"],
            text_color=COLORS["accent"]
        )
        title.pack(anchor="w", pady=(0, 10))

        filter_frame = ctk.CTkFrame(self.frame, fg_color="transparent")
        filter_frame.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(
            filter_frame,
            text="Filtrar por Categoría:",
            font=FONTS["body"],
            text_color=COLORS["text"]
        ).pack(side="left", padx=(0, 10))

        self.combo_filtro = ctk.CTkComboBox(
            filter_frame,
            values=["Todas", "A", "B", "C"],
            font=FONTS["body"],
            dropdown_font=FONTS["body"],
            width=120,
            command=self.filtrar
        )
        self.combo_filtro.set("Todas")
        self.combo_filtro.pack(side="left")

        self.lbl_count = ctk.CTkLabel(
            filter_frame,
            text="0 registros",
            font=FONTS["body"],
            text_color=COLORS["text_muted"]
        )
        self.lbl_count.pack(side="right")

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

        self.text_table.tag_config("A", foreground=ABC_COLORS["A"])
        self.text_table.tag_config("B", foreground=ABC_COLORS["B"])
        self.text_table.tag_config("C", foreground=ABC_COLORS["C"])
        self.text_table.tag_config("header", foreground=COLORS["accent"])

        self.df_actual = None

    def cargar_datos(self, df):
        self.df_actual = df
        self.mostrar_tabla(df)

    def mostrar_tabla(self, df):
        self.text_table.delete("1.0", "end")

        if df is None or len(df) == 0:
            self.lbl_count.configure(text="0 registros")
            return

        header_line = f"{'SKU':<<12} {'Producto':<<14} {'Cat':<<4} {'Pas':<<4} {'Rack':<<5} {'Niv':<<4} {'X':<<4} {'Y':<<4} {'Demanda':<<8}\n"
        self.text_table.insert("end", header_line, "header")
        self.text_table.insert("end", "-" * 75 + "\n", "header")

        for _, row in df.head(500).iterrows():
            sku = str(row['SKU'])[:11]
            prod = str(row['Producto'])[:13]
            cat = str(row.get('Categoria_ABC', '-'))[:3]
            pas = str(row['Pasillo'])[:3]
            rack = str(row['Estanteria'])[:4]
            niv = str(row['Nivel'])[:3]
            x = str(row['Coordenada_X'])[:3]
            y = str(row['Coordenada_Y'])[:3]
            dem = str(int(row.get('Cantidad_Solicitada', 0)))[:7]

            line = f"{sku:<12} {prod:<14} {cat:<4} {pas:<4} {rack:<5} {niv:<4} {x:<4} {y:<4} {dem:<8}\n"
            tag = cat if cat in ["A", "B", "C"] else None
            self.text_table.insert("end", line, tag)

        self.lbl_count.configure(text=f"{len(df)} registros (mostrando {min(len(df), 500)})")

    def filtrar(self, seleccion):
        if self.df_actual is None:
            return

        if seleccion == "Todas":
            df_filtrado = self.df_actual
        else:
            df_filtrado = self.df_actual[self.df_actual['Categoria_ABC'] == seleccion]

        self.mostrar_tabla(df_filtrado)