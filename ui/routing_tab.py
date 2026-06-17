# ui/routing_tab.py

import customtkinter as ctk
from config.settings import COLORS, FONTS
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.pyplot as plt


class RoutingTab:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app

        self.frame = ctk.CTkFrame(parent, fg_color=COLORS["bg"])
        self.frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Título
        title = ctk.CTkLabel(
            self.frame,
            text="Ruta de Picking Optimizada",
            font=FONTS["subtitle"],
            text_color=COLORS["accent"]
        )
        title.pack(anchor="w", pady=(0, 10))

        # Info frame
        self.info_frame = ctk.CTkFrame(self.frame, fg_color=COLORS["surface"])
        self.info_frame.pack(fill="x", pady=(0, 10))

        self.lbl_info = ctk.CTkLabel(
            self.info_frame,
            text="Ejecute la simulación de picking para ver la ruta.",
            font=FONTS["body"],
            text_color=COLORS["text"],
            wraplength=800,
            justify="left"
        )
        self.lbl_info.pack(padx=15, pady=15)

        # Gráfico de ruta
        chart_frame = ctk.CTkFrame(self.frame, fg_color=COLORS["surface"])
        chart_frame.pack(fill="both", expand=True, pady=(0, 10))

        self.fig_ruta = Figure(figsize=(8, 5), dpi=100, facecolor=COLORS["surface"])
        self.ax_ruta = self.fig_ruta.add_subplot(111)
        self.ax_ruta.set_facecolor(COLORS["surface"])

        self.canvas_ruta = FigureCanvasTkAgg(self.fig_ruta, chart_frame)
        self.canvas_ruta.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

        # Tabla de secuencia
        seq_frame = ctk.CTkFrame(self.frame, fg_color="transparent")
        seq_frame.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(
            seq_frame,
            text="Secuencia de Recogida:",
            font=FONTS["body_bold"],
            text_color=COLORS["text"]
        ).pack(anchor="w")

        self.text_seq = ctk.CTkTextbox(
            seq_frame,
            font=FONTS["mono"],
            fg_color=COLORS["surface"],
            text_color=COLORS["text"],
            border_width=0,
            height=120,
            wrap="none"
        )
        self.text_seq.pack(fill="x", pady=5)

        self.text_seq.tag_config("header", foreground=COLORS["accent"])

    def configurar_ejes(self, ax):
        ax.tick_params(colors=COLORS["text"])
        for spine in ax.spines.values():
            spine.set_color("#45475a")
        ax.set_xlabel("Coordenada X (metros)", color=COLORS["text"])
        ax.set_ylabel("Coordenada Y (metros)", color=COLORS["text"])

    def actualizar_ruta(self, router, skus_ruta, dist_secuencial, dist_opt, reduccion):
        """Actualiza el gráfico de ruta y la tabla de secuencia."""
        self.ax_ruta.clear()
        self.ax_ruta.set_facecolor(COLORS["surface"])
        self.configurar_ejes(self.ax_ruta)

        # Obtener coordenadas de la ruta
        ruta_coords = [(0, 0)]
        for sku in skus_ruta:
            if sku in router.inventario_dict:
                ruta_coords.append((
                    router.inventario_dict[sku]['Coordenada_X'],
                    router.inventario_dict[sku]['Coordenada_Y']
                ))
        ruta_coords.append((0, 0))

        # Dibujar línea de ruta con gradiente
        xs = [p[0] for p in ruta_coords]
        ys = [p[1] for p in ruta_coords]

        for i in range(len(ruta_coords) - 1):
            color_intensity = i / max(len(ruta_coords) - 2, 1)
            color = plt.cm.viridis(color_intensity)
            self.ax_ruta.plot([xs[i], xs[i+1]], [ys[i], ys[i+1]],
                             color=color, linewidth=2.5, alpha=0.8, zorder=1)

        # Puntos de recogida numerados
        for i, (sku, coord) in enumerate(zip(skus_ruta, ruta_coords[1:-1]), 1):
            self.ax_ruta.scatter(coord[0], coord[1], s=200, c='#f38ba8',
                                edgecolors='white', linewidths=2, zorder=3)
            self.ax_ruta.annotate(f"{i}\n{sku}", (coord[0], coord[1]),
                                 textcoords="offset points", xytext=(0, 12),
                                 ha='center', fontsize=8, color='white', fontweight='bold')

        # Punto inicio/fin
        self.ax_ruta.scatter(0, 0, s=300, c='#a6e3a1', marker='*',
                            edgecolors='white', linewidths=2, zorder=4)
        self.ax_ruta.annotate("INICIO/FIN", (0, 0),
                             textcoords="offset points", xytext=(0, -20),
                             ha='center', fontsize=9, color='#a6e3a1', fontweight='bold')

        self.ax_ruta.set_title("Ruta de Picking Optimizada (TSP - Vecino Más Cercano)",
                              color=COLORS["text"], fontsize=12, fontweight='bold')
        self.ax_ruta.grid(True, alpha=0.2, color='white')

        self.fig_ruta.tight_layout()
        self.canvas_ruta.draw()

        # Actualizar info
        info_text = (
            f"SKUs en ruta: {len(skus_ruta)}\n"
            f"Distancia Inicial: {dist_secuencial} m\n"
            f"Distancia Optimizada: {dist_opt} m\n"
            f"Optimización: {reduccion:.2f}%"
        )
        self.lbl_info.configure(text=info_text)

        # Actualizar tabla de secuencia
        self.text_seq.delete("1.0", "end")

        header = f"{'Orden':<<6} {'SKU':<<12} {'X':<<5} {'Y':<<5} {'Dist. desde ant.':<<16}\n"
        self.text_seq.insert("end", header, "header")
        self.text_seq.insert("end", "-" * 50 + "\n", "header")

        punto_ant = (0, 0)
        for i, sku in enumerate(skus_ruta, 1):
            if sku in router.inventario_dict:
                coord = (router.inventario_dict[sku]['Coordenada_X'],
                        router.inventario_dict[sku]['Coordenada_Y'])
                dist = router.calcular_distancia_manhattan(punto_ant, coord)
                line = f"{i:<6} {sku:<12} {coord[0]:<5} {coord[1]:<5} {dist:<16}\n"
                self.text_seq.insert("end", line)
                punto_ant = coord

        dist_return = router.calcular_distancia_manhattan(punto_ant, (0, 0))
        self.text_seq.insert("end", f"{'—':<6} {'RETORNO':<12} {'0':<5} {'0':<5} {dist_return:<16}\n")