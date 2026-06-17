# core/router.py

import pandas as pd 
from typing import List, Tuple


class PickingRouter:
    def __init__(self, df_inventario: pd.DataFrame):
        self.inventario_dict = df_inventario.set_index('SKU')[
            ['Coordenada_X', 'Coordenada_Y']
        ].to_dict('index')

    @staticmethod
    def calcular_distancia_manhattan(p1: Tuple[int, int], p2: Tuple[int, int]) -> int:
        return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])

    def resolver_tsp_nearest_neighbor(self, skus_pedido: List[str]) -> Tuple[List[Tuple[int, int]], int, List[str]]:
        punto_inicio = (0, 0)
        coordenadas_visitar = []
        sku_mapeo = {}

        for sku in skus_pedido:
            if sku in self.inventario_dict:
                coord = (
                    self.inventario_dict[sku]['Coordenada_X'],
                    self.inventario_dict[sku]['Coordenada_Y']
                )
                coordenadas_visitar.append(coord)
                sku_mapeo[coord] = sku

        if not coordenadas_visitar:
            return [punto_inicio], 0, []

        ruta = [punto_inicio]
        skus_ordenados = []
        distancia_total = 0
        punto_actual = punto_inicio

        while coordenadas_visitar:
            siguiente_punto = min(
                coordenadas_visitar,
                key=lambda p: self.calcular_distancia_manhattan(punto_actual, p)
            )
            distancia_total += self.calcular_distancia_manhattan(punto_actual, siguiente_punto)
            ruta.append(siguiente_punto)
            skus_ordenados.append(sku_mapeo[siguiente_punto])
            coordenadas_visitar.remove(siguiente_punto)
            punto_actual = siguiente_punto

        distancia_total += self.calcular_distancia_manhattan(punto_actual, punto_inicio)
        ruta.append(punto_inicio)

        return ruta, distancia_total, skus_ordenados