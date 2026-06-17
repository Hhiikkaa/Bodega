# ui/dashboard_tab.py

import customtkinter as ctk
from config.settings import COLORS, FONTS, ABC_COLORS
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class DashboardTab:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app

        self.frame = ctk.CTkScrollableFrame(parent, fg_color=COLORS["bg"])
        self.frame.pack(fill="both", expand=True, padx=10, pady=10)

        title = ctk.CTkLabel(
            self.frame,
            text="Panel de Control",
            font=FONTS["title"],
            text_color=COLORS["accent"]
        )
        title.pack(anchor="w", pady=(0, 15))

        self.metrics_frame = ctk.CTkFrame(self.frame, fg_color="transparent")
        self.metrics_frame.pack(fill="x", pady=10)

        self.metric_cards = {}

        metricas = [
            ("total_skus", "Total SKUs", "0", COLORS["accent"]),
            ("total_pedidos", "Total Pedidos", "0", COLORS["success"]),
            ("dist_inicial", "Dist. Inicial", "0 m", COLORS["warning"]),
            ("dist_opt", "Dist. Optimizada", "0 m", COLORS["accent"]),
            ("reduccion", "Reducción", "0%", COLORS["success"]),
        ]

        for key, label, default, color in metricas:
            card = self.crear_tarjeta(self.metrics_frame, label, default, color)
            card.pack(side="left", fill="both", expand=True, padx=5)
            self.metric_cards[key] = card

        charts_frame = ctk.CTkFrame(self.frame, fg_color="transparent")
        charts_frame.pack(fill="both", expand=True, pady=15)

        abc_frame = ctk.CTkFrame(charts_frame, fg_color=COLORS["surface"])
        abc_frame.pack(side="left", fill="both", expand=True, padx=(0, 5))

        self.fig_abc = Figure(figsize=(5, 3.5), dpi=100, facecolor=COLORS["surface"])
        self.ax_abc = self.fig_abc.add_subplot(111)
        self.ax_abc.set_facecolor(COLORS["surface"])
        self.configurar_ejes(self.ax_abc)
        self.ax_abc.set_title("Distribución ABC", color=COLORS["text"], fontsize=11, fontweight="bold")

        self.canvas_abc = FigureCanvasTkAgg(self.fig_abc, abc_frame)
        self.canvas_abc.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

        pareto_frame = ctk.CTkFrame(charts_frame, fg_color=COLORS["surface"])
        pareto_frame.pack(side="right", fill="both", expand=True, padx=(5, 0))

        self.fig_pareto = Figure(figsize=(5, 3.5), dpi=100, facecolor=COLORS["surface"])
        self.ax_pareto = self.fig_pareto.add_subplot(111)
        self.ax_pareto.set_facecolor(COLORS["surface"])
        self.configurar_ejes(self.ax_pareto)
        self.ax_pareto.set_title("Curva de Pareto", color=COLORS["text"], fontsize=11, fontweight="bold")

        self.canvas_pareto = FigureCanvasTkAgg(self.fig_pareto, pareto_frame)
        self.canvas_pareto.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

    def crear_tarjeta(self, parent, titulo, valor, color):
        card = ctk.CTkFrame(parent, fg_color=COLORS["surface"], corner_radius=10)

        lbl_titulo = ctk.CTkLabel(
            card,
            text=titulo,
            font=FONTS["small"],
            text_color=COLORS["text_muted"]
        )
        lbl_titulo.pack(pady=(15, 5))

        lbl_valor = ctk.CTkLabel(
            card,
            text=valor,
            font=FONTS["metric"],
            text_color=color
        )
        lbl_valor.pack(pady=(0, 15))

        card.valor_label = lbl_valor
        return card

    def configurar_ejes(self, ax):
        ax.tick_params(colors=COLORS["text"])
        for spine in ax.spines.values():
            spine.set_color("#45475a")
        ax.xaxis.label.set_color(COLORS["text"])
        ax.yaxis.label.set_color(COLORS["text"])

    def actualizar_metricas(self, skus, pedidos, dist_ini, dist_opt, reduccion):
        self.metric_cards["total_skus"].valor_label.configure(text=str(skus))
        self.metric_cards["total_pedidos"].valor_label.configure(text=str(pedidos))
        self.metric_cards["dist_inicial"].valor_label.configure(text=f"{dist_ini} m")
        self.metric_cards["dist_opt"].valor_label.configure(text=f"{dist_opt} m")
        self.metric_cards["reduccion"].valor_label.configure(text=f"{reduccion:.1f}%")

    def actualizar_grafico_abc(self, conteos):
        self.ax_abc.clear()
        self.ax_abc.set_facecolor(COLORS["surface"])
        self.configurar_ejes(self.ax_abc)
        self.ax_abc.set_title("Distribución ABC", color=COLORS["text"], fontsize=11, fontweight="bold")

        categorias = ["A", "B", "C"]
        valores = [conteos.get(cat, 0) for cat in categorias]
        colores = [ABC_COLORS["A"], ABC_COLORS["B"], ABC_COLORS["C"]]

        bars = self.ax_abc.bar(categorias, valores, color=colores, edgecolor="white", linewidth=1.5)

        for bar, val in zip(bars, valores):
            self.ax_abc.text(
                bar.get_x() + bar.get_width() / 2.,
                bar.get_height() + max(valores) * 0.02,
                str(val),
                ha="center", va="bottom",
                color=COLORS["text"], fontsize=12, fontweight="bold"
            )

        self.ax_abc.set_ylabel("Cantidad de SKUs", color=COLORS["text"])
        self.fig_abc.tight_layout()
        self.canvas_abc.draw()

    def actualizar_grafico_pareto(self, df):
        self.ax_pareto.clear()
        self.ax_pareto.set_facecolor(COLORS["surface"])
        self.configurar_ejes(self.ax_pareto)
        self.ax_pareto.set_title("Curva de Pareto", color=COLORS["text"], fontsize=11, fontweight="bold")

        df_sorted = df.sort_values("Cantidad_Solicitada", ascending=False).reset_index(drop=True)
        pct_acum = df_sorted["Cantidad_Solicitada"].cumsum() / df_sorted["Cantidad_Solicitada"].sum() * 100

        x = range(len(df_sorted))
        self.ax_pareto.fill_between(x, pct_acum, alpha=0.6, color=COLORS["accent"])
        self.ax_pareto.plot(x, pct_acum, color=COLORS["accent"], linewidth=2)

        self.ax_pareto.axhline(y=80, color=ABC_COLORS["A"], linestyle="--", linewidth=1.5, label="80% (Clase A)")
        self.ax_pareto.axhline(y=95, color=ABC_COLORS["B"], linestyle="--", linewidth=1.5, label="95% (Clase B)")

        self.ax_pareto.set_ylabel("Demanda Acumulada (%)", color=COLORS["text"])
        self.ax_pareto.set_xlabel("SKUs (ordenados por demanda)", color=COLORS["text"])
        self.ax_pareto.legend(facecolor=COLORS["surface"], edgecolor="#45475a", labelcolor=COLORS["text"])
        self.ax_pareto.set_ylim(0, 105)

        self.fig_pareto.tight_layout()
        self.canvas_pareto.draw()