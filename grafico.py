import os
import sys

# CRÍTICO: Configurar encoding ANTES de importar psycopg2
os.environ['PGCLIENTENCODING'] = 'UTF8'
os.environ['PYTHONIOENCODING'] = 'utf-8'

import psycopg2
import pandas as pd
import matplotlib.pyplot as plt

# CONFIGURACIÓN - USA LA BASE DE DATOS CORRECTA
DB_CONFIG = {
    'dbname': 'genetica_comparada',  # ← CAMBIO AQUÍ
    'user': 'postgres',
    'password': '123',
    'host': 'localhost',
    'port': '5432'
}

def conectar_db():
    """Conecta a PostgreSQL"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        conn.set_client_encoding('UTF8')
        print("✓ Conexión exitosa a PostgreSQL\n")
        return conn
    except Exception as e:
        print(f"✗ Error de conexión: {e}")
        print(f"\nVerifica que la base de datos '{DB_CONFIG['dbname']}' existe")
        return None

def consultar_vista_gc(conn):
    """Consulta la vista comparacion_gc"""
    query = "SELECT * FROM comparacion_gc ORDER BY especie, gc_porcentaje DESC;"
    
    try:
        df = pd.read_sql_query(query, conn)
        print(f"✓ Registros obtenidos: {len(df)}\n")
        return df
    except Exception as e:
        print(f"✗ Error al consultar vista: {e}")
        print("\nVerifica que la vista 'comparacion_gc' existe:")
        print("  SELECT * FROM information_schema.views WHERE table_name = 'comparacion_gc';")
        return None

def generar_grafico_barras(df, archivo_salida='grafico_gc.png'):
    """Genera gráfico de barras del contenido GC"""
    if df is None or df.empty:
        print("⚠ No hay datos para graficar")
        return
    
    fig, ax = plt.subplots(figsize=(12, 7))
    
    especies = df['especie'].unique()
    colores = {'Bos taurus': '#2E86AB', 'Theobroma cacao': '#A23B72'}
    
    x_pos = range(len(df))
    bar_colors = [colores.get(esp, '#F18F01') for esp in df['especie']]
    
    bars = ax.bar(x_pos, df['gc_porcentaje'], color=bar_colors, 
                  alpha=0.8, edgecolor='black', linewidth=0.5)
    
    ax.set_xlabel('Secuencias', fontsize=13, fontweight='bold')
    ax.set_ylabel('Contenido GC (%)', fontsize=13, fontweight='bold')
    ax.set_title('Comparación de Contenido GC entre Especies', 
                 fontsize=15, fontweight='bold', pad=20)
    ax.set_xticks(x_pos)
    
    # Etiquetas del eje X
    if 'id_secuencia' in df.columns:
        ax.set_xticklabels(df['id_secuencia'], rotation=45, ha='right', fontsize=9)
    elif 'id' in df.columns:
        ax.set_xticklabels(df['id'], rotation=45, ha='right', fontsize=9)
    else:
        ax.set_xticklabels([f"Seq{i+1}" for i in range(len(df))], rotation=45, ha='right', fontsize=9)
    
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    ax.set_ylim(0, max(df['gc_porcentaje']) * 1.15)
    
    # Leyenda
    from matplotlib.patches import Rectangle
    legend_elements = [Rectangle((0,0),1,1, fc=colores.get(esp, '#999'), 
                                 label=esp, alpha=0.8) for esp in especies]
    ax.legend(handles=legend_elements, loc='upper right', fontsize=10, framealpha=0.9)
    
    # Valores sobre barras
    for i, val in enumerate(df['gc_porcentaje']):
        ax.text(i, val + max(df['gc_porcentaje'])*0.02, 
                f"{val:.1f}%", ha='center', va='bottom', 
                fontsize=9, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(archivo_salida, dpi=300, bbox_inches='tight')
    print(f"✓ Gráfico guardado: {archivo_salida}")
    plt.close()

def generar_grafico_comparativo(df, archivo_salida='comparacion_especies.png'):
    """Genera gráfico comparativo de promedios por especie"""
    if df is None or df.empty:
        return
    
    resumen = df.groupby('especie').agg({
        'gc_porcentaje': ['mean', 'min', 'max'],
        'longitud': 'mean'
    }).round(2)
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    especies = resumen.index
    gc_promedio = resumen[('gc_porcentaje', 'mean')]
    colores = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D']
    
    # Gráfico 1: Contenido GC
    bars1 = ax1.bar(especies, gc_promedio, 
                    color=colores[:len(especies)], 
                    alpha=0.8, edgecolor='black', linewidth=1.5)
    ax1.set_ylabel('Contenido GC Promedio (%)', fontsize=12, fontweight='bold')
    ax1.set_title('Contenido GC Promedio por Especie', fontsize=14, fontweight='bold', pad=15)
    ax1.grid(axis='y', alpha=0.3, linestyle='--')
    ax1.set_ylim(0, max(gc_promedio) * 1.2)
    ax1.set_xticklabels(especies, rotation=15, ha='right')
    
    for i, bar in enumerate(bars1):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + max(gc_promedio)*0.02,
                f'{height:.2f}%', ha='center', va='bottom', fontweight='bold', fontsize=11)
    
    # Gráfico 2: Longitud
    longitud_promedio = resumen[('longitud', 'mean')]
    bars2 = ax2.bar(especies, longitud_promedio, 
                    color=colores[:len(especies)], 
                    alpha=0.8, edgecolor='black', linewidth=1.5)
    ax2.set_ylabel('Longitud Promedio (bp)', fontsize=12, fontweight='bold')
    ax2.set_title('Longitud Promedio de Secuencias', fontsize=14, fontweight='bold', pad=15)
    ax2.grid(axis='y', alpha=0.3, linestyle='--')
    ax2.set_ylim(0, max(longitud_promedio) * 1.2)
    ax2.set_xticklabels(especies, rotation=15, ha='right')
    
    for i, bar in enumerate(bars2):
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height + max(longitud_promedio)*0.02,
                f'{int(height)} bp', ha='center', va='bottom', fontweight='bold', fontsize=11)
    
    plt.tight_layout()
    plt.savefig(archivo_salida, dpi=300, bbox_inches='tight')
    print(f"✓ Gráfico comparativo guardado: {archivo_salida}")
    plt.close()

def exportar_csv(df, archivo_salida='resultados_gc.csv'):
    """Exporta resultados a CSV"""
    if df is None or df.empty:
        print("⚠ No hay datos para exportar")
        return
    
    try:
        df.to_csv(archivo_salida, index=False, encoding='utf-8-sig')
        print(f"✓ Datos exportados a: {archivo_salida}")
    except Exception as e:
        print(f"✗ Error al exportar CSV: {e}")

def generar_estadisticas(df):
    """Genera estadísticas descriptivas"""
    if df is None or df.empty:
        return
    
    print("\n" + "="*70)
    print(" "*20 + "ESTADÍSTICAS DE CONTENIDO GC")
    print("="*70)
    
    print("\n📊 Resumen por especie:")
    print("-" * 70)
    resumen = df.groupby('especie').agg({
        'gc_porcentaje': ['count', 'mean', 'min', 'max', 'std'],
        'longitud': 'mean'
    }).round(2)
    resumen.columns = ['Num_Seq', 'GC_Prom(%)', 'GC_Min(%)', 'GC_Max(%)', 'GC_Std', 'Long_Prom(bp)']
    print(resumen.to_string())
    
    print("\n" + "="*70)
    print(" "*20 + "COMPARACIÓN DETALLADA")
    print("="*70)
    
    for i, especie in enumerate(df['especie'].unique(), 1):
        df_especie = df[df['especie'] == especie]
        print(f"\n🔬 Especie {i}: {especie}")
        print(f"   {'─'*60}")
        print(f"   • Número de secuencias: {len(df_especie)}")
        print(f"   • GC promedio: {df_especie['gc_porcentaje'].mean():.2f}%")
        print(f"   • GC mínimo: {df_especie['gc_porcentaje'].min():.2f}%")
        print(f"   • GC máximo: {df_especie['gc_porcentaje'].max():.2f}%")
        if df_especie['gc_porcentaje'].std() > 0:
            print(f"   • Desviación estándar GC: {df_especie['gc_porcentaje'].std():.2f}%")
        print(f"   • Longitud promedio: {df_especie['longitud'].mean():.0f} bp")
    
    # Análisis comparativo
    if len(df['especie'].unique()) >= 2:
        print("\n" + "="*70)
        print(" "*20 + "ANÁLISIS COMPARATIVO")
        print("="*70)
        
        especies_list = list(df['especie'].unique())
        esp1_data = df[df['especie'] == especies_list[0]]['gc_porcentaje'].mean()
        esp2_data = df[df['especie'] == especies_list[1]]['gc_porcentaje'].mean()
        diferencia = abs(esp1_data - esp2_data)
        
        print(f"\n📈 Diferencia de contenido GC promedio: {diferencia:.2f}%")
        if esp1_data > esp2_data:
            print(f"   → {especies_list[0]} tiene mayor contenido GC (+{diferencia:.2f}%)")
            print(f"   → Esto puede indicar mayor estabilidad térmica del ADN")
        else:
            print(f"   → {especies_list[1]} tiene mayor contenido GC (+{diferencia:.2f}%)")
            print(f"   → Esto puede indicar mayor estabilidad térmica del ADN")

def main():
    """Función principal"""
    print("\n" + "="*70)
    print(" "*15 + "ANÁLISIS DE CONTENIDO GC - SESIÓN 4")
    print("="*70 + "\n")
    
    print(f"Base de datos: {DB_CONFIG['dbname']}")
    print(f"Host: {DB_CONFIG['host']}:{DB_CONFIG['port']}\n")
    
    conn = conectar_db()
    
    if conn:
        try:
            df = consultar_vista_gc(conn)
            
            if df is not None and not df.empty:
                print("📋 Datos obtenidos de la vista comparacion_gc:")
                print("-" * 70)
                print(df.to_string(index=False))
                
                generar_estadisticas(df)
                
                print("\n" + "="*70)
                print(" "*20 + "GENERANDO GRÁFICOS Y ARCHIVOS")
                print("="*70 + "\n")
                
                generar_grafico_barras(df)
                generar_grafico_comparativo(df)
                exportar_csv(df)
                
                print("\n" + "="*70)
                print(" "*20 + "✓ ANÁLISIS COMPLETADO EXITOSAMENTE")
                print("="*70)
                print("\n📁 Archivos generados:")
                print("   • grafico_gc.png")
                print("   • comparacion_especies.png")
                print("   • resultados_gc.csv")
                print("\n" + "="*70 + "\n")
            else:
                print("⚠ No se obtuvieron datos de la vista")
                print("\nPosibles causas:")
                print("  1. La vista 'comparacion_gc' no existe")
                print("  2. La vista está vacía (no hay datos en las tablas)")
                print("  3. Error en la función calcular_gc_porcentaje()")
                print("\nVerifica en pgAdmin:")
                print("  SELECT * FROM comparacion_gc;")
                
        except Exception as e:
            print(f"\n✗ Error durante la ejecución: {e}")
            import traceback
            traceback.print_exc()
            
        finally:
            conn.close()
            print("\n🔌 Conexión cerrada")
    else:
        print("\n✗ No se pudo conectar a PostgreSQL")
        print(f"\n💡 Verifica en pgAdmin que la base de datos '{DB_CONFIG['dbname']}' existe")

if __name__ == "__main__":
    main()