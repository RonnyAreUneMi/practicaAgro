"""
Script simplificado para leer archivos FASTA y generar CSV
Archivos: especie1.fasta (Bos taurus) y especie2.fasta (Theobroma cacao)
"""

from Bio import SeqIO
import pandas as pd


def leer_fasta(archivo, nombre_especie, categoria):
    """
    Lee un archivo FASTA y extrae la información
    """
    secuencias = []
    
    print(f"\n{'='*60}")
    print(f"Procesando: {archivo}")
    print(f"Especie: {nombre_especie}")
    print(f"{'='*60}")
    
    try:
        with open(archivo, 'r') as handle:
            for record in SeqIO.parse(handle, "fasta"):
                # Extraer información
                id_acceso = record.id
                encabezado = record.description
                secuencia_adn = str(record.seq).upper()
                longitud = len(record.seq)
                
                # Crear registro
                info = {
                    'nombre_cientifico': nombre_especie,
                    'interes_agro': categoria,
                    'id_acceso': id_acceso,
                    'encabezado': encabezado,
                    'secuencia_adn': secuencia_adn,
                    'longitud': longitud
                }
                
                secuencias.append(info)
                
                print(f"✓ ID: {id_acceso}")
                print(f"  Longitud: {longitud} bp")
                print(f"  Secuencia (inicio): {secuencia_adn[:50]}...")
        
        print(f"\n✓ Total extraído: {len(secuencias)} secuencia(s)")
        return secuencias
        
    except FileNotFoundError:
        print(f"✗ ERROR: No se encontró el archivo '{archivo}'")
        print(f"  Asegúrate de que el archivo esté en la misma carpeta que este script")
        return []
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return []


def main():
    print("\n" + "="*60)
    print("EXTRACTOR DE SECUENCIAS FASTA")
    print("="*60)
    
    # Leer archivo 1: Bos taurus (Ganadería)
    secuencias1 = leer_fasta(
        'especie1.fasta',
        'Bos taurus',
        'Ganadería'
    )
    
    # Leer archivo 2: Theobroma cacao (Cultivo)
    secuencias2 = leer_fasta(
        'especie2.fasta',
        'Theobroma cacao',
        'Cultivo'
    )
    
    # Combinar todas las secuencias
    todas_secuencias = secuencias1 + secuencias2
    
    if len(todas_secuencias) > 0:
        # Crear DataFrame
        df = pd.DataFrame(todas_secuencias)
        
        # Mostrar resumen
        print(f"\n{'='*60}")
        print("RESUMEN GENERAL")
        print(f"{'='*60}")
        print(f"Total de secuencias procesadas: {len(df)}")
        print(f"\nDetalles por especie:")
        print(df.groupby('nombre_cientifico')['id_acceso'].count())
        
        # Guardar CSV
        archivo_csv = 'secuencias_geneticas.csv'
        df.to_csv(archivo_csv, index=False, encoding='utf-8')
        print(f"\n✓ ARCHIVO CSV GENERADO: {archivo_csv}")
        
        # Mostrar vista previa
        print(f"\n{'='*60}")
        print("VISTA PREVIA DEL CSV")
        print(f"{'='*60}")
        print(df[['nombre_cientifico', 'id_acceso', 'longitud']].to_string(index=False))
        
        print(f"\n{'='*60}")
        print("✓ PROCESO COMPLETADO")
        print(f"{'='*60}")
        print(f"\nArchivo generado: {archivo_csv}")
        print("Siguiente paso: Ejecuta 'cargar_a_postgres.py' para cargar a la base de datos")
        
    else:
        print("\n✗ No se procesaron secuencias. Verifica los archivos FASTA.")


if __name__ == "__main__":
    main()