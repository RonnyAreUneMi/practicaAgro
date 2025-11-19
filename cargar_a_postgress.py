import pandas as pd
import psycopg2

DB_CONFIG = {
    'dbname': 'genetica_comparada',
    'user': 'postgres',
    'password': '123',
    'host': 'localhost',
    'port': '5432'
}

csv_file = 'secuencias_geneticas.csv'

try:
    conn = psycopg2.connect(**DB_CONFIG)
    print("Conexion exitosa")
    
    df = pd.read_csv(csv_file)
    cursor = conn.cursor()
    
    for _, row in df.iterrows():
        cursor.execute("""
            INSERT INTO especies (nombre_cientifico, interes_agro)
            VALUES (%s, %s)
            ON CONFLICT (nombre_cientifico) DO UPDATE 
            SET interes_agro = EXCLUDED.interes_agro
            RETURNING especie_id;
        """, (row['nombre_cientifico'], row['interes_agro']))
        
        especie_id = cursor.fetchone()[0]
        
        cursor.execute("""
            INSERT INTO secuencias (especie_id, id_acceso, encabezado, secuencia_adn, longitud)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (id_acceso) DO NOTHING;
        """, (especie_id, row['id_acceso'], row['encabezado'], 
              row['secuencia_adn'], int(row['longitud'])))
        
        conn.commit()
        print(f"Cargado: {row['id_acceso']}")
    
    cursor.close()
    conn.close()
    print("\nCarga completada")
    
except Exception as e:
    print(f"Error: {e}")