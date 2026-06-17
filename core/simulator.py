# core/simulator.py

import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta


class DataSimulator:
    """Generador de datos sintéticos adaptativos."""

    def __init__(self, num_pasillos: int, num_estanterias: int, num_niveles: int, num_skus: int):
        self.num_pasillos = num_pasillos
        self.num_estanterias = num_estanterias
        self.num_niveles = num_niveles
        self.num_skus = num_skus

    def generar_inventario(self) -> pd.DataFrame:
        skus_data = []
        categorias_iniciales = ['A', 'B', 'C']
        pesos_iniciales = [0.1, 0.3, 0.6]

        for i in range(1, self.num_skus + 1):
            sku = f"SKU-{i:04d}"
            producto = f"Producto_Ref_{i}"
            categoria = np.random.choice(categorias_iniciales, p=pesos_iniciales)

            pasillo = random.randint(1, self.num_pasillos)
            estanteria = random.randint(1, self.num_estanterias)
            nivel = random.randint(1, self.num_niveles)

            coord_x = pasillo * 2
            coord_y = estanteria * 3

            skus_data.append([
                sku, producto, categoria, pasillo, estanteria, nivel, coord_x, coord_y
            ])

        df_inventario = pd.DataFrame(skus_data, columns=[
            'SKU', 'Producto', 'Categoria_ABC', 'Pasillo', 'Estanteria',
            'Nivel', 'Coordenada_X', 'Coordenada_Y'
        ])
        return df_inventario

    def generar_historial_pedidos(self, df_inventario: pd.DataFrame, num_pedidos: int = 1000) -> pd.DataFrame:
        pedidos_data = []
        skus_disponibles = df_inventario['SKU'].tolist()

        pesos_demanda = np.random.exponential(scale=1.0, size=len(skus_disponibles))
        pesos_demanda /= pesos_demanda.sum()

        fecha_inicio = datetime.now() - timedelta(days=90)

        for id_pedido in range(1, num_pedidos + 1):
            fecha_pedido = fecha_inicio + timedelta(days=random.randint(0, 90))
            num_articulos = random.randint(2, 6)
            skus_pedido = np.random.choice(
                skus_disponibles, size=num_articulos, replace=False, p=pesos_demanda
            )

            for sku in skus_pedido:
                cantidad = random.randint(1, 5)
                pedidos_data.append([
                    f"PED-{id_pedido:05d}",
                    fecha_pedido.strftime('%Y-%m-%d'),
                    sku,
                    cantidad
                ])

        df_pedidos = pd.DataFrame(pedidos_data, columns=[
            'ID_Pedido', 'Fecha', 'SKU', 'Cantidad_Solicitada'
        ])
        return df_pedidos