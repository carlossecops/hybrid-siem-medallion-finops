# Hybrid SIEM & FinOps Data Lakehouse

Arquitetura de ingestão, normalização e detecção de ameaças baseada no padrão **Medallion (Bronze, Prata e Ouro)** para ambientes híbridos (Windows Server On-Premises + Cloud). O projeto foca na redução de custos de armazenamento e ingestão SIEM (FinOps) através da filtragem na origem e compressão colunar em Apache Parquet.

## Contexto e Arquitetura

Em operações tradicionais de SecOps, o envio irrestrito de logs brutos do Windows Event Viewer e Firewalls para plataformas SIEM em nuvem gera altos custos de licenciamento e ingestão, uma vez que mais de 90% dos eventos representam tráfego operacional normal (ruído).

Para resolver esse gargalo sem comprometer a rastreabilidade forense, a arquitetura foi dividida em três camadas:

```mermaid
flowchart LR
    A[Windows Server AD / File Server<br>Event IDs 4663, 4660, 4625] -->|Ingestão & Compressão| B[(Camada BRONZE<br>Parquet + ZSTD Particionado)]
    B -->|Data Quality & Filtro de Ruído<br>DuckDB| C[(Camada PRATA<br>Eventos Suspeitos Enriquecidos)]
    C -->|Correlação Temporal SIEM| D[(Camada OURO<br>Alertas Críticos)]
    D -->|Webhook / API| E[SOC / Azure Sentinel / Teams]
```

* **Camada Bronze (Raw / Forense):** Armazena 100% dos eventos coletados em formato **Apache Parquet com compressão ZSTD**, particionados por data (`data_particao=YYYY-MM-DD`). Garante retenção de baixo custo para auditoria e *Partition Pruning* em consultas históricas.
* **Camada Prata (Trusted / Normalizada):** Executa validações de qualidade de dados (*Data Quality Gate*) e utiliza o motor analítico **DuckDB** (*in-process*) para descartar eventos rotineiros (logons normais e leituras autorizadas), mantendo apenas eventos de risco enriquecidos com o contexto organizacional.
* **Camada Ouro (Refined / Alertas):** Aplica regras de correlação baseadas em janela temporal (ex: múltiplas exclusões de arquivos críticos em intervalo inferior a 60 segundos) para gerar alertas acionáveis de alta confiança.

## Benchmark de Eficiência e FinOps

O script `03_finops_harness.py` submete o pipeline a uma carga de estresse de **50.000 eventos** para validar o impacto financeiro e computacional da compressão colunar frente ao formato tradicional JSON:

| Métrica | Ingestão Tradicional (JSON Bruto) | Arquitetura Lakehouse (Parquet ZSTD) | Impacto |
| :--- | :--- | :--- | :--- |
| **Volume em Disco / Banda (50k eventos)** | 13.27 MB | 0.24 MB | **-98.2% de redução** |
| **Volume Elegível para SIEM Cloud** | 100% dos logs | ~0.05% (apenas Camada Ouro) | **Redução drástica de ingestão** |
| **Motor de Processamento** | Cluster distribuído 24/7 | DuckDB sob demanda | **Zero custo de ociosidade** |

## Estrutura do Repositório

* `01_hardening_on_premises.md`: Especificações de segmentação de rede, Active Directory (OUs, GPOs), auditoria nativa NTFS e estratégia de migração.
* `02_pipeline_medalhao.py`: Pipeline completo implementando geração de eventos, particionamento Bronze, validação de Data Quality, filtragem Prata e detecção temporal Ouro.
* `03_finops_harness.py`: Test Harness automatizado para medição de taxa de compressão, latência de consulta analítica e throughput.
* `requirements.txt`: Dependências do projeto (`duckdb`, `pandas`, `pyarrow`).

## Execução Local

```bash
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Executar o pipeline Medalhão (Bronze -> Prata -> Ouro)
python 02_pipeline_medalhao.py

# 3. Executar o benchmark de estresse e compressão
python 03_finops_harness.py
```

## Sobre o Autor

Profissional de infraestrutura e segurança da informação em evolução para Engenharia de Dados e SecOps. Projeto concebido a partir da experiência prática na reestruturação, hardening e migração de ambientes críticos Windows Server, aplicando boas práticas de engenharia de dados para tornar a operação de segurança escalável e financeiramente sustentável.

## Evidência de Execução Local
<img width="1090" height="617" alt="image" src="https://github.com/user-attachments/assets/43acd1d1-c685-4183-b1a2-46e8bcd8bb2a" />




