# core/optimizer.py

import pandas as pd


class LayoutOptimizer:
    def __init__(self, df_inventario: pd.DataFrame, df_pedidos: pd.DataFrame):
        self.df_inventario = df_inventario.copy()
        self.df_pedidos = df_pedidos.copy()

    def ejecutar_analisis_abc(self) -> pd.DataFrame:
        rotacion = self.df_pedidos.groupby('SKU')['Cantidad_Solicitada'].sum().reset_index()
        self.df_inventario = self.df_inventario.drop(columns=['Categoria_ABC'], errors='ignore')

        df_merged = pd.merge(self.df_inventario, rotacion, on='SKU', how='left').fillna(0)
        df_merged = df_merged.sort_values(by='Cantidad_Solicitada', ascending=False).reset_index(drop=True)

        df_merged['Pct_Acumulado'] = df_merged['Cantidad_Solicitada'].cumsum() / df_merged['Cantidad_Solicitada'].sum()

        df_merged['Categoria_ABC'] = pd.cut(
            df_merged['Pct_Acumulado'],
            bins=[0, 0.80, 0.95, 1.01],
            labels=['A', 'B', 'C'],
            include_lowest=True
        )
        self.df_inventario = df_merged.drop(columns=['Pct_Acumulado'])
        return self.df_inventario

    def optimizar_slotting(self) -> pd.DataFrame:
        df_opt = self.df_inventario.copy()

        posiciones_fisicas = df_opt[[
            'Pasillo', 'Estanteria', 'Nivel', 'Coordenada_X', 'Coordenada_Y'
        ]].copy()
        posiciones_fisicas['Distancia_Origen'] = (
            posiciones_fisicas['Coordenada_X'] + posiciones_fisicas['Coordenada_Y']
        )
        posiciones_ordenadas = posiciones_fisicas.sort_values(
            by='Distancia_Origen'
        ).reset_index(drop=True)

        df_opt = df_opt.sort_values(
            by='Cantidad_Solicitada', ascending=False
        ).reset_index(drop=True)

        df_opt['Pasillo'] = posiciones_ordenadas['Pasillo']
        df_opt['Estanteria'] = posiciones_ordenadas['Estanteria']
        df_opt['Nivel'] = posiciones_ordenadas['Nivel']
        df_opt['Coordenada_X'] = posiciones_ordenadas['Coordenada_X']
        df_opt['Coordenada_Y'] = posiciones_ordenadas['Coordenada_Y']

        return df_opt