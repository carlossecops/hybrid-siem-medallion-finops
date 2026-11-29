import time
import os
import importlib
import duckdb

pipeline = importlib.import_module("02_pipeline_medalhao")
gerar_logs_windows_simulados = pipeline.gerar_logs_windows_simulados

def rodar_benchmark_harness():
    print("[HARNESS ENGINEERING] Iniciando teste de estresse com 50.000 eventos...")
    inicio = time.time()
    
    df_stress = gerar_logs_windows_simulados(50000)
    
    json_path = "datalake/benchmark_raw.json"
    parquet_path = "datalake/benchmark_optimized.parquet"
    
    df_stress.to_json(json_path, orient="records")
    df_stress.to_parquet(parquet_path, engine="pyarrow", compression="zstd", index=False)
    
    tamanho_json_mb = os.path.getsize(json_path) / (1024 * 1024)
    tamanho_parquet_mb = os.path.getsize(parquet_path) / (1024 * 1024)
    economia = (1 - (tamanho_parquet_mb / tamanho_json_mb)) * 100
    
    t_query_ini = time.time()
    duckdb.sql(f"SELECT setor, COUNT(*) FROM '{parquet_path}' GROUP BY setor").fetchall()
    tempo_query = time.time() - t_query_ini
    
    tempo_total = time.time() - inicio
    
    print("\nRESULTADO DO BENCHMARK FINOPS:")
    print(f"- Tamanho Ingestao Tradicional (JSON): {tamanho_json_mb:.2f} MB")
    print(f"- Tamanho Camada Bronze (Parquet ZSTD): {tamanho_parquet_mb:.2f} MB")
    print(f"- Economia de Armazenamento e Banda: {economia:.1f}%")
    print(f"- Latencia de Consulta Analitica (50k linhas): {tempo_query:.4f} segundos")
    print(f"- Tempo Total de Execucao do Harness: {tempo_total:.2f} segundos")
    
    os.remove(json_path)
    os.remove(parquet_path)

if __name__ == "__main__":
    rodar_benchmark_harness()
