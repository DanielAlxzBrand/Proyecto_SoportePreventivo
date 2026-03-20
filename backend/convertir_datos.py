import pandas as pd
import sqlite3
import os

# Detecta automáticamente la carpeta donde está este script
ruta_actual = os.path.dirname(os.path.abspath(__file__))
archivo_csv = os.path.join(ruta_actual, 'Updated_IT_Help_Desk_50k (2).csv')
nombre_db = os.path.join(ruta_actual, 'soporte.db')

def crear_base_datos():
    # Verificación de seguridad
    if not os.path.exists(archivo_csv):
        print(f"ERROR: No encuentro el archivo en: {archivo_csv}")
        print("Asegurate de que el CSV esté dentro de la misma carpeta que este script.")
        return

    print("Leyendo CSV...")
    df = pd.read_csv(archivo_csv)
    
    df.columns = [c.strip() for c in df.columns]
    
    conexion = sqlite3.connect(nombre_db)
    
    print("Insertando 50,000 registros en la base de datos... espera un momento.")
    df.to_sql('tickets', conexion, if_exists='replace', index=False)
    
    conexion.close()
    print(f"¡Listo! Se ha creado el archivo '{nombre_db}' en la carpeta.")

if __name__ == '__main__':
    crear_base_datos()