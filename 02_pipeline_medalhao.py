import os
import random
from datetime import datetime, timedelta
import pandas as pd
import duckdb

os.makedirs("datalake/bronze", exist_ok=True)
os.makedirs("datalake/prata", exist_ok=True)
os.makedirs("datalake/ouro", exist_ok=True)

def gerar_logs_windows_simulados(qtd=2000):
    print(f"[ON-PREMISES] Coletando {qtd} eventos do Windows Event Viewer...")
    usuarios = [
        ("11122233344", "OPERACIONAL_A"),
        ("55566677788", "OPERACIONAL_B"),
        ("99900011122", "ADMINISTRATIVO"),
        ("33344455566", "DIRETORIA"),
        ("99999999999", "DESCONHECIDO")
    ]
    eventos_possiveis = [
        (4663, "Leitura de arquivo", "INFO"),
        (4624, "Logon bem-sucedido", "INFO"),
        (4660, "Exclusao de arquivo critico", "ALTO"),
        (4625, "Falha de logon (Senha incorreta)", "MEDIO")
    ]
    
    dados = []
    base_time = datetime.now()
    
    for _ in range(qtd):
        user, setor = random.choice(usuarios)
        event_id, desc, risco = random.choices(
            eventos_possiveis, weights=[60, 30, 2, 8], k=1
        )[0]
        
        dados.append({
            "timestamp": (base_time - timedelta(seconds=random.randint(0, 3600))).isoformat(),
            "hostname": "SRV-FILES-01.corp.local",
            "event_id": event_id,
            "usuario_id": user,
            "setor": setor,
            "descricao": desc,
            "caminho_arquivo": f"D:\\CORPORATIVO\\{setor}\\relatorio_{random.randint(1,50)}.xlsx",
            "ip_origem": f"192.168.10.{random.randint(10, 250)}"
        })
        
    # Injetando anomalia real: 25 exclusoes criticas em uma janela de 30 segundos
    for j in range(25):
        dados.append({
            "timestamp": (base_time - timedelta(seconds=random.randint(0, 30))).isoformat(),
            "hostname": "SRV-FILES-01.corp.local",
            "event_id": 4660,
            "usuario_id": "11122233344",
            "setor": "OPERACIONAL_A",
            "descricao": "Exclusao de arquivo critico",
            "caminho_arquivo": f"D:\\CORPORATIVO\\ADMINISTRATIVO\\confidencial_{j}.pdf",
            "ip_origem": "192.168.10.99"
        })
        
    return pd.DataFrame(dados)

def validar_qualidade_dados(df):
    """Data Quality Gate: impede a propagacao de lotes corrompidos ou nulos."""
    if df.empty:
        raise ValueError("FALHA DE QUALIDADE: Lote de logs vazio.")
    if df["event_id"].isnull().any() or df["usuario_id"].isnull().any():
        raise ValueError("FALHA DE QUALIDADE: Campos obrigatorios (event_id/usuario_id) contem valores nulos.")
    print("[DATA QUALITY] Validacao de schema e integridade aprovada.")

def executar_pipeline():
    # 1. CAMADA BRONZE: Particionamento por data + Parquet ZSTD
    df_raw = gerar_logs_windows_simulados(2000)
    validar_qualidade_dados(df_raw)
    
    data_hoje = datetime.now().strftime("%Y-%m-%d")
    bronze_dir = f"datalake/bronze/data_particao={data_hoje}"
    os.makedirs(bronze_dir, exist_ok=True)
    bronze_path = f"{bronze_dir}/windows_events_raw.parquet"
    
    df_raw.to_parquet(bronze_path, engine="pyarrow", compression="zstd", index=False)
    print(f"[BRONZE] {len(df_raw)} eventos particionados em Parquet ZSTD: {bronze_path}")

    # 2. CAMADA PRATA: Filtragem de ruido via DuckDB
    prata_path = "datalake/prata/eventos_filtrados.parquet"
    query_prata = f"""
        COPY (
            SELECT 
                CAST(timestamp AS TIMESTAMP) AS data_evento,
                hostname,
                event_id,
                usuario_id,
                setor,
                descricao,
                caminho_arquivo,
                ip_origem
            FROM 'datalake/bronze/**/*.parquet'
            WHERE event_id IN (4660, 4625)
        ) TO '{prata_path}' (FORMAT PARQUET, COMPRESSION ZSTD);
    """
    duckdb.sql(query_prata)
    qtd_prata = duckdb.sql(f"SELECT COUNT(*) FROM '{prata_path}'").fetchone()[0]
    print(f"[PRATA] Ruido descartado. Restaram {qtd_prata} eventos suspeitos em: {prata_path}")

    # 3. CAMADA OURO: Correlacao SIEM com Janela Temporal (1 minuto)
    ouro_path = "datalake/ouro/alertas_criticos_siem.parquet"
    query_ouro = f"""
        COPY (
            SELECT 
                usuario_id,
                setor,
                ip_origem,
                event_id,
                COUNT(*) AS total_ocorrencias,
                MIN(data_evento) AS inicio_anomalia,
                MAX(data_evento) AS fim_anomalia,
                DATE_DIFF('second', MIN(data_evento), MAX(data_evento)) AS duracao_segundos,
                'CRITICO - POSSIVEL RANSOMWARE OU EXFILTRACAO' AS status_alerta
            FROM '{prata_path}'
            WHERE event_id = 4660
            GROUP BY usuario_id, setor, ip_origem, event_id
            HAVING COUNT(*) >= 10 
               AND DATE_DIFF('second', MIN(data_evento), MAX(data_evento)) <= 60
        ) TO '{ouro_path}' (FORMAT PARQUET, COMPRESSION ZSTD);
    """
    duckdb.sql(query_ouro)
    alertas = duckdb.sql(f"SELECT * FROM '{ouro_path}'").df()
    print(f"[OURO] Alertas criticos gerados para o SIEM Cloud: {len(alertas)}\n")
    print("RESUMO DOS ALERTAS DETECTADOS:")
    print(alertas.to_string(index=False))

if __name__ == "__main__":
    executar_pipeline()
