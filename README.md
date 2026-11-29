# Hybrid SIEM & FinOps Data Lakehouse (Arquitetura Medalhão)

> **Engenharia de Dados & Cybersecurity aplicados à redução de custos em ambientes híbridos (Windows Server On-Premises + Cloud).**

##  O Problema de Negócio
Empresas enfrentam dois grandes gargalos na gestão de logs e segurança:
1. **Custo Exorbitante ("Motor de Opala"):** Enviar gigabytes de logs brutos do Windows e Firewall diretamente para ferramentas SIEM na nuvem (AWS/Azure) gera faturas altíssimas com dados irrelevantes (ruído).
2. **Falta de Visibilidade e Gargalos:** Ambientes On-Premises mal segmentados e sem auditoria de arquivos ficam vulneráveis a Ransomware e exfiltração de dados.

## 🏗️ Arquitetura da Solução (Medalhão + FinOps)

```mermaid
flowchart LR
    A[Windows Server AD / Firewall<br>Event IDs 4663, 4660, 4625] -->|Coleta & Compressão| B[(1-Camada BRONZE<br>Parquet + ZSTD)]
    B -->|Filtro de Ruído & Enriquecimento<br>DuckDB / Polars| C[( 2-Camada PRATA<br>Dados Limpos + Setor)]
    C -->|Regras de Detecção SIEM| D[( 3-Camada OURO<br>Alertas Críticos)]
    D -->|Webhook Baixo Custo| E[ Teams / Azure Sentinel]
```

* **1- Camada Bronze (Raw):** Armazena 100% dos logs brutos convertidos em **Apache Parquet (compressão ZSTD)** para auditoria forense, reduzindo o tamanho em disco em até **85%**.
* **2- Camada Prata (Trusted):** Utiliza **DuckDB** (processamento *in-process* ultrarrápido e sem custo de cluster) para descartar ruídos e cruzar o usuário com sua Unidade Organizacional (OU).
* **3- Camada Ouro (Refined):** Contém apenas eventos de alto risco (ex: exclusão em massa de arquivos ou força bruta) prontos para disparar alertas na nuvem.

## Resultados de Engenharia & FinOps (Benchmark Harness)
O script `03_finops_harness.py` submete o pipeline a um ataque simulado de **50.000 eventos por minuto** para comparar o custo computacional:

| Métrica | Abordagem Tradicional (SIEM Bruto) | Nossa Arquitetura (Medalhão + Parquet) | Ganho |
| :--- | :--- | :--- | :--- |
| **Armazenamento (50k logs)** | ~13.27 MB (JSON/Texto) | ~0.24 MB (Parquet ZSTD) | **-98% de espaço** |
| **Ingestão na Nuvem** | 100% dos eventos pagos | Apenas 0.2% (Camada Ouro) | **Economia drástica** |
| **Infraestrutura** | Cluster Spark 24/7 | DuckDB sob demanda | **Zero custo ocioso** |

## Como Executar Localmente
```bash
# 1. Instale as dependências leves
pip install -r requirements.txt

# 2. Execute o pipeline completo (Gera logs -> Bronze -> Prata -> Ouro)
python 02_pipeline_medalhao.py

# 3. Execute o teste de estresse e custo (Harness Engineering)
python 03_finops_harness.py
```

## Sobre o Autor & Transição de Carreira
Projeto desenvolvido a partir da experiência prática na reestruturação, hardening e migração de infraestrutura crítica Windows Server (Active Directory, GPOs, NTFS e Auditoria nativa), aplicando conceitos modernos de **Engenharia de Dados, FinOps e SecOps**.

## Evidência de Execução Real
<img width="1111" height="557" alt="image" src="https://github.com/user-attachments/assets/59f44fa2-cec6-4fa4-b6fb-c75af9ee3713" />

