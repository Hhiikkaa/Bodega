# ui/sidebar.py

import customtkinter as ctk
from config.settings import COLORS, FONTS, WINDOW


class Sidebar(ctk.CTkFrame):
    def __init__(self, parent, app):
        # parent = la ventana raíz
        # app = instancia de LogisticaApp (para acceder a sus métodos)
        super().__init__(
            parent,
            width=WINDOW["sidebar_width"],
            fg_color=COLORS["surface"]
        )
        self.app = app

        # Evitar que el frame se encoja
        self.grid_propagate(False)

        # Construir las secciones
        self.build_title()
        self.build_parameters()
        self.build_action_buttons()
        self.build_picking_section()
        self.build_global_actions()

    def build_title(self):
        """Título del panel."""
        title = ctk.CTkLabel(
            self,
            text="Configuración",
            font=FONTS["subtitle"],
            text_color=COLORS["accent"]
        )
        title.pack(padx=20, pady=(20, 10), anchor="w")

        # Línea separadora
        line = ctk.CTkFrame(self, height=2, fg_color=COLORS["border"])
        line.pack(fill="x", padx=15, pady=5)

    def build_parameters(self):
        """Campos de entrada para los parámetros de la bodega."""
        # Frame contenedor
        params = ctk.CTkFrame(self, fg_color="transparent")
        params.pack(fill="x", padx=15, pady=10)

        # Lista de parámetros: (label, valor_default, atributo)
        campos = [
            ("Cantidad de SKUs:", "500", "entry_skus"),
            ("Número de Pasillos:", "10", "entry_pasillos"),
            ("Racks por Pasillo:", "6", "entry_racks"),
            ("Niveles de Altura:", "3", "entry_niveles"),
            ("Pedidos a Simular:", "1000", "entry_pedidos"),
        ]

        for label_text, default, attr_name in campos:
            # Label
            label = ctk.CTkLabel(
                params,
                text=label_text,
                font=FONTS["body"],
                text_color=COLORS["text"]
            )
            label.pack(anchor="w", pady=(8, 0))

            # Entry
            entry = ctk.CTkEntry(
                params,
                font=FONTS["body"],
                fg_color=COLORS["border"],
                text_color=COLORS["text"],
                border_width=0,
                height=32
            )
            entry.insert(0, default)
            entry.pack(fill="x", pady=(2, 0))

            # Guardar referencia en self para acceder luego
            setattr(self, attr_name, entry)

    def build_action_buttons(self):
        """Botones para ejecutar cada paso del flujo."""
        # Separador
        line = ctk.CTkFrame(self, height=2, fg_color=COLORS["border"])
        line.pack(fill="x", padx=15, pady=15)

        # Frame contenedor
        buttons = ctk.CTkFrame(self, fg_color="transparent")
        buttons.pack(fill="x", padx=15, pady=5)

        # Configuración de cada botón: (texto, color, método)
        acciones = [
            ("1. Generar Datos", COLORS["accent"], self.app.paso1_generar_datos),
            ("2. Análisis ABC", COLORS["purple"], self.app.paso2_analisis_abc),
            ("3. Optimizar Slotting", COLORS["yellow"], self.app.paso3_optimizar_slotting),
            ("4. Simular Picking", COLORS["success"], self.app.paso4_simular_picking),
        ]

        for texto, color, comando in acciones:
            btn = ctk.CTkButton(
                buttons,
                text=texto,
                font=FONTS["body_bold"],
                fg_color=color,
                text_color=COLORS["bg"],
                hover_color=self.lighten_color(color),
                height=40,
                corner_radius=8,
                command=comando
            )
            btn.pack(fill="x", pady=5)

    def build_picking_section(self):
        """Campo para ingresar SKUs manualmente."""
        # Separador
        line = ctk.CTkFrame(self, height=2, fg_color=COLORS["border"])
        line.pack(fill="x", padx=15, pady=15)

        # Label
        label = ctk.CTkLabel(
            self,
            text="SKUs para Ruta (separados por coma):",
            font=FONTS["small"],
            text_color=COLORS["text_muted"]
        )
        label.pack(anchor="w", padx=15)

        # Entry
        self.entry_skus_picking = ctk.CTkEntry(
            self,
            font=FONTS["body"],
            fg_color=COLORS["border"],
            text_color=COLORS["text"],
            border_width=0,
            height=32
        )
        self.entry_skus_picking.insert(0, "SKU-0002, SKU-0010, SKU-0050")
        self.entry_skus_picking.pack(fill="x", padx=15, pady=5)

        # Botón aleatorio
        btn_random = ctk.CTkButton(
            self,
            text="Elegir Pedido Aleatorio",
            font=FONTS["body"],
            fg_color="#74c7ec",
            text_color=COLORS["bg"],
            height=32,
            corner_radius=8,
            command=self.app.elegir_pedido_aleatorio
        )
        btn_random.pack(fill="x", padx=15, pady=5)

    def build_global_actions(self):
        """Botones de acción global."""
        # Separador
        line = ctk.CTkFrame(self, height=2, fg_color=COLORS["border"])
        line.pack(fill="x", padx=15, pady=15)

        # Ejecutar todo
        btn_all = ctk.CTkButton(
            self,
            text="Ejecutar Todo el Flujo",
            font=FONTS["body_bold"],
            fg_color=COLORS["danger"],
            text_color="white",
            hover_color="#f5a0b5",
            height=48,
            corner_radius=8,
            command=self.app.ejecutar_flujo_completo
        )
        btn_all.pack(fill="x", padx=15, pady=10)

        # Exportar
        btn_export = ctk.CTkButton(
            self,
            text="Exportar Resultados",
            font=FONTS["body"],
            fg_color="#6c7086",
            text_color=COLORS["text"],
            height=32,
            corner_radius=8,
            command=self.app.exportar_resultados
        )
        btn_export.pack(fill="x", padx=15, pady=5)

    def lighten_color(self, hex_color):
        """Aclara un color hexadecimal para el efecto hover."""
        # Conversión simple: sumar 20 a cada canal
        hex_color = hex_color.lstrip("#")
        rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        rgb = tuple(min(255, c + 20) for c in rgb)
        return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"