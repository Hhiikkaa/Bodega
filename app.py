# app.py

import customtkinter as ctk
from config.settings import COLORS, WINDOW
from ui.sidebar import Sidebar
from ui.logs_tab import LogsTab
from ui.dashboard_tab import DashboardTab
from ui.inventory_tab import InventoryTab
from ui.orders_tab import OrdersTab
from core.simulator import DataSimulator
from core.optimizer import LayoutOptimizer
from core.router import PickingRouter
from ui.heatmap_tab import HeatmapTab
from ui.routing_tab import RoutingTab 

class LogisticaApp:
    def __init__(self, root):
        self.root = root

        self.df_inv_inicial = None
        self.df_pedidos = None
        self.df_inv_analizado = None
        self.df_inv_optimizado = None

        self.dist_secuencial = 0
        self.dist_optimizada = 0
        self.reduccion_kpi = 0
        self.skus_test = []

        self.build_ui()

    def build_ui(self):
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

        self.sidebar = Sidebar(self.root, self)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        self.content = ctk.CTkTabview(
            self.root,
            fg_color=COLORS["bg"],
            segmented_button_fg_color=COLORS["surface"],
            segmented_button_selected_color=COLORS["accent"],
            segmented_button_selected_hover_color=COLORS["accent"],
            text_color=COLORS["text"],
        )
        self.content.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)

        self.tab_dashboard = self.content.add("Dashboard")
        self.tab_inventario = self.content.add("Inventario")
        self.tab_pedidos = self.content.add("Pedidos")
        self.tab_heatmaps = self.content.add("Mapas de Calor")
        self.tab_routing = self.content.add("Ruta Picking")
        self.tab_logs = self.content.add("Logs")

        self.dashboard = DashboardTab(self.tab_dashboard, self)
        self.inventory = InventoryTab(self.tab_inventario, self)
        self.orders = OrdersTab(self.tab_pedidos, self)

        # Mapas de Calor real
        self.heatmaps = HeatmapTab(self.tab_heatmaps, self)

        # Ruta Picking real
        self.routing = RoutingTab(self.tab_routing, self)

        self.logs = LogsTab(self.tab_logs)

    def get_params(self):
        try:
            return {
                'skus': int(self.sidebar.entry_skus.get() or 500),
                'pasillos': int(self.sidebar.entry_pasillos.get() or 10),
                'racks': int(self.sidebar.entry_racks.get() or 6),
                'niveles': int(self.sidebar.entry_niveles.get() or 3),
                'pedidos': int(self.sidebar.entry_pedidos.get() or 1000),
            }
        except ValueError:
            self.logs.log("Error: valores numéricos inválidos", "error")
            return None

    def paso1_generar_datos(self):
        params = self.get_params()
        if not params:
            return

        self.logs.log("=" * 50, "title")
        self.logs.log("PASO 1: Generación de Datos", "title")
        self.logs.log(f"SKUs: {params['skus']}, Pasillos: {params['pasillos']}, Racks: {params['racks']}, Niveles: {params['niveles']}, Pedidos: {params['pedidos']}")

        simulador = DataSimulator(
            params['pasillos'], params['racks'],
            params['niveles'], params['skus']
        )

        self.df_inv_inicial = simulador.generar_inventario()
        self.df_pedidos = simulador.generar_historial_pedidos(
            self.df_inv_inicial, params['pedidos']
        )

        self.logs.log(f"Inventario: {len(self.df_inv_inicial)} SKUs", "success")
        self.logs.log(f"Pedidos: {len(self.df_pedidos)} líneas", "success")

        self.inventory.cargar_datos(self.df_inv_inicial)
        self.orders.cargar_datos(self.df_pedidos)
        self.dashboard.actualizar_metricas(
            skus=len(self.df_inv_inicial),
            pedidos=len(self.df_pedidos),
            dist_ini=self.dist_secuencial,
            dist_opt=self.dist_optimizada,
            reduccion=self.reduccion_kpi
        )

    def paso2_analisis_abc(self):
        if self.df_inv_inicial is None or self.df_pedidos is None:
            self.logs.log("Error: primero genera los datos (Paso 1)", "error")
            return

        self.logs.log("=" * 50, "title")
        self.logs.log("PASO 2: Análisis ABC (Pareto)", "title")

        optimizer = LayoutOptimizer(self.df_inv_inicial, self.df_pedidos)
        self.df_inv_analizado = optimizer.ejecutar_analisis_abc()

        conteos = self.df_inv_analizado['Categoria_ABC'].value_counts()
        self.logs.log(f"Clase A (Alta rotación): {conteos.get('A', 0)} SKUs", "success")
        self.logs.log(f"Clase B (Media rotación): {conteos.get('B', 0)} SKUs", "success")
        self.logs.log(f"Clase C (Baja rotación): {conteos.get('C', 0)} SKUs", "success")

        self.inventory.cargar_datos(self.df_inv_analizado)
        self.dashboard.actualizar_grafico_abc(conteos)
        self.dashboard.actualizar_grafico_pareto(self.df_inv_analizado)

    def paso3_optimizar_slotting(self):
        if self.df_inv_analizado is None:
            self.logs.log("Error: primero análisis ABC (Paso 2)", "error")
            return

        self.logs.log("=" * 50, "title")
        self.logs.log("PASO 3: Optimización de Slotting", "title")

        optimizer = LayoutOptimizer(self.df_inv_analizado, self.df_pedidos)
        self.df_inv_optimizado = optimizer.optimizar_slotting()

        self.logs.log("Slotting optimizado", "success")
        self.logs.log("Productos de alta rotación reubicados cerca del origen (0,0)", "info")
        self.heatmaps.actualizar_heatmaps(
            self.df_inv_analizado,
            self.df_inv_optimizado,
            self.df_pedidos
        )

    def paso4_simular_picking(self):
        if self.df_inv_optimizado is None:
            self.logs.log("Error: primero slotting (Paso 3)", "error")
            return

        self.logs.log("=" * 50, "title")
        self.logs.log("PASO 4: Simulación de Picking", "title")

        skus_input = self.sidebar.entry_skus_picking.get().strip()
        if skus_input:
            self.skus_test = [s.strip().upper() for s in skus_input.split(",") if s.strip()]
            self.logs.log(f"SKUs manuales: {self.skus_test}")
        else:
            pedido_azar = self.df_pedidos['ID_Pedido'].sample(1).values[0]
            self.skus_test = self.df_pedidos[
                self.df_pedidos['ID_Pedido'] == pedido_azar
            ]['SKU'].tolist()
            self.logs.log(f"Pedido aleatorio: {pedido_azar}")

        self.logs.log(f"SKUs en ruta: {self.skus_test}")

        router_inicial = PickingRouter(self.df_inv_analizado)
        router_optimizado = PickingRouter(self.df_inv_optimizado)

        coordenadas_iniciales = [
            (router_inicial.inventario_dict[sku]['Coordenada_X'],
             router_inicial.inventario_dict[sku]['Coordenada_Y'])
            for sku in self.skus_test if sku in router_inicial.inventario_dict
        ]

        self.dist_secuencial = 0
        punto_ant = (0, 0)
        for c in coordenadas_iniciales:
            self.dist_secuencial += router_inicial.calcular_distancia_manhattan(punto_ant, c)
            punto_ant = c
        self.dist_secuencial += router_inicial.calcular_distancia_manhattan(punto_ant, (0, 0))

        _, self.dist_optimizada, skus_ruta_opt = router_optimizado.resolver_tsp_nearest_neighbor(self.skus_test)

        self.reduccion_kpi = (
            (self.dist_secuencial - self.dist_optimizada) / self.dist_secuencial * 100
        ) if self.dist_secuencial > 0 else 0

        self.logs.log(f"Distancia Inicial: {self.dist_secuencial} m", "warning")
        self.logs.log(f"Distancia Optimizada: {self.dist_optimizada} m", "success")
        self.logs.log(f"Reducción: {self.reduccion_kpi:.2f}%", "success")
        self.logs.log(f"Secuencia: {skus_ruta_opt}", "info")

        self.dashboard.actualizar_metricas(
            skus=len(self.df_inv_inicial),
            pedidos=len(self.df_pedidos),
            dist_ini=self.dist_secuencial,
            dist_opt=self.dist_optimizada,
            reduccion=self.reduccion_kpi
        )
        
        self.routing.actualizar_ruta(
            router_optimizado,
            skus_ruta_opt,
            self.dist_secuencial,
            self.dist_optimizada,
            self.reduccion_kpi
        )

    def elegir_pedido_aleatorio(self):
        if self.df_pedidos is None:
            self.logs.log("Error: primero genera los datos (Paso 1)", "error")
            return

        pedido_azar = self.df_pedidos['ID_Pedido'].sample(1).values[0]
        skus = self.df_pedidos[self.df_pedidos['ID_Pedido'] == pedido_azar]['SKU'].tolist()
        self.sidebar.entry_skus_picking.delete(0, "end")
        self.sidebar.entry_skus_picking.insert(0, ", ".join(skus))
        self.logs.log(f"Pedido {pedido_azar}: {len(skus)} SKUs cargados", "info")

    def ejecutar_flujo_completo(self):
        self.logs.log("=" * 50, "title")
        self.logs.log("EJECUTANDO FLUJO COMPLETO", "title")

        self.paso1_generar_datos()
        if self.df_inv_inicial is not None:
            self.paso2_analisis_abc()
        if self.df_inv_analizado is not None:
            self.paso3_optimizar_slotting()
        if self.df_inv_optimizado is not None:
            self.paso4_simular_picking()

        self.logs.log("🎉 Flujo completo finalizado", "success")

    def exportar_resultados(self):
        self.logs.log("Exportar: próximo paso del tutorial", "warning")