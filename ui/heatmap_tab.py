# ui/heatmap_tab.py

import customtkinter as ctk
from config.settings import COLORS, FONTS
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import seaborn as sns


class HeatmapTab:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app

        self.frame = ctk.CTkFrame(parent, fg_color=COLORS["bg"])
        self.frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Título
        title = ctk.CTkLabel(
            self.frame,
            text="Mapas de Calor Operativos",
            font=FONTS["subtitle"],
            text_color=COLORS["accent"]
        )
        title.pack(anchor="w", pady=(0, 15))

        # Frame para dos gráficos lado a lado
        charts_frame = ctk.CTkFrame(self.frame, fg_color="transparent")
        charts_frame.pack(fill="both", expand=True)

        # Heatmap Inicial
        left_frame = ctk.CTkFrame(charts_frame, fg_color=COLORS["surface"])
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 5))

        lbl_inicial = ctk.CTkLabel(
            left_frame,
            text="Layout Inicial",
            font=FONTS["body_bold"],
            text_color=COLORS["warning"]
        )
        lbl_inicial.pack(pady=10)

        self.fig_inicial = Figure(figsize=(5, 4), dpi=100, facecolor=COLORS["surface"])
        self.ax_inicial = self.fig_inicial.add_subplot(111)
        self.ax_inicial.set_facecolor(COLORS["surface"])

        self.canvas_inicial = FigureCanvasTkAgg(self.fig_inicial, left_frame)
        self.canvas_inicial.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

        # Heatmap Optimizado
        right_frame = ctk.CTkFrame(charts_frame, fg_color=COLORS["surface"])
        right_frame.pack(side="right", fill="both", expand=True, padx=(5, 0))

        lbl_optimizado = ctk.CTkLabel(
            right_frame,
            text="Layout Optimizado",
            font=FONTS["body_bold"],
            text_color=COLORS["success"]
        )
        lbl_optimizado.pack(pady=10)

        self.fig_optimizado = Figure(figsize=(5, 4), dpi=100, facecolor=COLORS["surface"])
        self.ax_optimizado = self.fig_optimizado.add_subplot(111)
        self.ax_optimizado.set_facecolor(COLORS["surface"])

        self.canvas_optimizado = FigureCanvasTkAgg(self.fig_optimizado, right_frame)
        self.canvas_optimizado.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

    def configurar_ejes(self, ax, titulo):
        ax.tick_params(colors=COLORS["text"])
        for spine in ax.spines.values():
            spine.set_color("#45475a")
        ax.set_title(titulo, color=COLORS["text"], fontsize=11, fontweight="bold")
        ax.set_xlabel("Pasillos", color=COLORS["text"])
        ax.set_ylabel("Estanterías", color=COLORS["text"])

    def actualizar_heatmaps(self, df_inicial, df_optimizado, df_pedidos):
        """Actualiza ambos heatmaps con los datos."""
        import pandas as pd

        # Frecuencia de visitas por SKU
        frecuencia_sku = df_pedidos.groupby('SKU').size().reset_index(name='Visitas')

        # --- Heatmap Inicial ---
        self.ax_inicial.clear()
        self.configurar_ejes(self.ax_inicial, "Tráfico disperso y desorganizado")

        df_mapa_ini = pd.merge(df_inicial, frecuencia_sku, on='SKU', how='left').fillna(0)
        matriz_ini = df_mapa_ini.pivot_table(
            values='Visitas', index='Estanteria', columns='Pasillo', aggfunc='sum'
        ).fillna(0)

        sns.heatmap(matriz_ini, annot=False, cmap="YlOrRd", linewidths=.5,
                    ax=self.ax_inicial, cbar_kws={'label': 'Visitas'})
        self.ax_inicial.invert_yaxis()
        self.fig_inicial.tight_layout()
        self.canvas_inicial.draw()

        # --- Heatmap Optimizado ---
        self.ax_optimizado.clear()
        self.configurar_ejes(self.ax_optimizado, "Concentración de flujo al frente")

        df_mapa_opt = pd.merge(df_optimizado, frecuencia_sku, on='SKU', how='left').fillna(0)
        matriz_opt = df_mapa_opt.pivot_table(
            values='Visitas', index='Estanteria', columns='Pasillo', aggfunc='sum'
        ).fillna(0)

        sns.heatmap(matriz_opt, annot=False, cmap="YlOrRd", linewidths=.5,
                    ax=self.ax_optimizado, cbar_kws={'label': 'Visitas'})
        self.ax_optimizado.invert_yaxis()
        self.fig_optimizado.tight_layout()
        self.canvas_optimizado.draw()