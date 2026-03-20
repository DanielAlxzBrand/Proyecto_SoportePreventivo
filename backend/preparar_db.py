import pandas as pd
import sqlite3
import os

# 1. Definir nombres de archivos
archivo_csv = 'Updated_IT_Help_Desk_50k (2).csv'
archivo_db = 'soporte.db'

def convertir_csv_a_sqlite():
    try:
        # 2. Leer el CSV usando pandas
        print(f"Leyendo el archivo {archivo_csv}...")
        df = pd.read_csv(archivo_csv)

        # 3. Limpiar nombres de columnas 
        df.columns = [c.strip() for c in df.columns]

        # 4. Crear conexión a SQLite (esto creará el archivo soporte.db automáticamente)
        conexion = sqlite3.connect(archivo_db)
        
        # 5. Exportar el contenido del CSV a una tabla llamada 'tickets'
        # Si la tabla ya existe, la reemplaza (if_exists='replace')
        print("Insertando datos en SQLite... esto puede tardar unos segundos.")
        df.to_sql('tickets', conexion, if_exists='replace', index=False)
        
        conexion.close()
        print(f"¡Éxito! Se ha creado '{archivo_db}' con {len(df)} registros.")

    except Exception as e:
        print(f"Hubo un error: {e}")

if __name__ == '__main__':
    convertir_csv_a_sqlite()