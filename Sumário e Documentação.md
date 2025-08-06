# Case Técnico - Pipeline de Análise de Dados 

> **Solução completa de ETL e Business Intelligence desenvolvida em Python com SQL avançado**

## Sumário Executivo

Este projeto demonstra a implementação de um **pipeline completo de dados** desde a extração até análises de negócio avançadas, seguindo as melhores práticas de engenharia de dados e padrões corporativos.

### Resultados Alcançados

- **35.736 clientes** processados com 100% de qualidade de dados
- **134.396 pedidos** integrados e analisados
- **Sistema de auditoria** completo implementado
- **5 análises de negócio** complexas com SQL avançado
- **Classificação TIERS** automática de clientes

---

## Arquitetura da Solução

```mermaid
flowchart TD
    A[Dados Brutos<br/>CSV Files] --> B[ETL Pipeline<br/>Python + Pandas]
    B --> C[SQLite Database<br/>Dados Estruturados]
    C --> D[Business Intelligence<br/>SQL Analytics]
    B --> E[Sistema de Log<br/>Auditoria Completa]
    D --> F[Insights de Negócio<br/>Dashboards & Reports]
```

### Estrutura Técnica do Projeto

```
PMWEB/
├── ETL.ipynb                 # Pipeline de dados (Extração → Transformação → Carga)
├── Analise_dados.ipynb       # Business Intelligence & SQL Analytics  
├── Cadastros.csv            # Dataset: 35.736 registros de clientes
├── Pedidos.csv              # Dataset: 134.396 transações comerciais
├── dados_analise.db         # Banco SQLite estruturado (12MB)
├── queries_backup.py        # Backup das consultas SQL complexas
└── README.md               # Documentação técnica completa
```

---

## Stack Tecnológico e Ferramentas

| **Categoria** | **Tecnologia** | **Propósito** |
|---------------|----------------|---------------|
| **Linguagem Principal** | Python 3.11+ | Pipeline ETL e análise de dados |
| **Manipulação de Dados** | pandas, numpy | Processamento e transformação |
| **Banco de Dados** | SQLite | Storage e consultas SQL |
| **Ambiente de Desenvolvimento** | Jupyter Notebooks | Análise interativa |
| **Controle de Qualidade** | Logging, Try/Catch | Monitoramento e auditoria |
| **Análise Avançada** | SQL + Window Functions | Business Intelligence |

---

## Pipeline ETL - Processo Técnico Detalhado

### Extração (Extract)

```python
# Carregamento robusto com tratamento de encoding
df_cadastros = pd.read_csv('Cadastros.csv', sep=';', encoding='utf-8')
df_pedidos = pd.read_csv('Pedidos.csv', sep=';', encoding='utf-8')
```

- **Validação automática** de estrutura de dados
- **Tratamento de encoding** (UTF-8) 
- **Log detalhado** de volumes carregados

### Transformação (Transform)

```python
# Conversões de tipo e padronização
df_cadastros_clean['DT_NASC'] = pd.to_datetime(df_cadastros_clean['DT_NASC'], format='%d/%m/%Y')
df_cadastros_clean['IDADE'] = (datetime.now() - df_cadastros_clean['DT_NASC']).dt.days // 365
df_cadastros_clean['NOME'] = df_cadastros_clean['NOME'].str.title()
```

**Transformações Implementadas:**

- **Conversão de datas** (formato brasileiro → datetime)
- **Cálculo de idade** automático
- **Padronização de nomes** (title case)
- **Criação de campos calculados** (valor total)
- **Validação de integridade** referencial

### Carregamento (Load)

```python
# Carga estruturada com sistema de log
df_cadastros_clean.to_sql('cadastros', conn, if_exists='replace', index=False)
registrar_log('cadastros', qtd_alterado=0, qtd_incluido=len(df_cadastros_clean))
```

**Características do Load:**

- **Banco SQLite** otimizado para consultas
- **Sistema de log estruturado** (padrão corporativo)
- **Controle transacional** com rollback
- **Métricas de qualidade** automatizadas

---

## Sistema de Log Corporativo Implementado

### Tabela LOG_DE_RODADAS (Conforme Especificação Técnica)

| **Campo** | **Tipo** | **Descrição** |
|-----------|----------|---------------|
| `ID_RODADA` | INTEGER (PK) | Sequencial automático da rodada |
| `DATA_RODADA` | TIMESTAMP | Timestamp automático da operação |
| `TABELA` | TEXT | Nome da tabela referenciada no log |
| `QTD_ALTERADO` | INTEGER | Quantidade de registros alterados |
| `QTD_INCLUIDO` | INTEGER | Quantidade de registros incluídos |

**Vantagens do Sistema:**

- **Auditoria completa** de todas as operações
- **Rastreabilidade** de volumes processados  
- **Detecção de anomalias** em tempo de execução
- **Métricas de performance** históricas

---

## Business Intelligence - Análises Implementadas

### Análise de Comportamento do Cliente

```sql
-- Segmentação por padrão de compra
SELECT c.ID, c.NOME, COUNT(p.COD_PEDIDO) as total_pedidos,
       CASE 
           WHEN COUNT(p.COD_PEDIDO) >= 5 THEN 'Alto'
           WHEN COUNT(p.COD_PEDIDO) >= 3 THEN 'Médio'
           ELSE 'Baixo'
       END as perfil_compra
FROM cadastros c LEFT JOIN pedidos p ON c.ID = p.COD_CLIENTE
GROUP BY c.ID, c.NOME
```

### Classificação TIERS Automática

```sql
-- Sistema de classificação por valor mensal
CASE 
    WHEN SUM(p.QUANTIDADE * p.VALOR_UNITARIO) >= 5000 THEN 'Super'
    WHEN SUM(p.QUANTIDADE * p.VALOR_UNITARIO) >= 2000 THEN 'Ouro'
    WHEN SUM(p.QUANTIDADE * p.VALOR_UNITARIO) >= 1000 THEN 'Prata'
    ELSE 'Básico'
END as tier_cliente
```

### Análise Temporal com Window Functions

```sql
-- Intervalo entre compras com LAG()
WITH pedidos_ordenados AS (
    SELECT c.ID, p.DT_PEDIDO,
           LAG(p.DT_PEDIDO) OVER (PARTITION BY c.ID ORDER BY p.DT_PEDIDO) as data_anterior,
           julianday(p.DT_PEDIDO) - julianday(LAG(p.DT_PEDIDO) OVER (...)) as dias_entre_compras
    FROM cadastros c INNER JOIN pedidos p ON c.ID = p.COD_CLIENTE
)
```

### Consolidações Específicas Desenvolvidas

| **Análise** | **Técnica SQL** | **Insight de Negócio** |
|-------------|-----------------|------------------------|
| **3.1** Pedidos Semestrais | CASE + GROUP BY | Sazonalidade de parcelamentos |
| **3.2** Ticket Médio Temporal | Agregações + Período | Evolução do valor médio |
| **3.3** Intervalo entre Compras | Window Functions (LAG) | Padrão de fidelidade |
| **3.4** Classificação TIERS | CASE + SUM | Segmentação automática |
| **3.5** Comparativo Temporal | CTEs + Pivot | Growth vs departamentos |

---

## Resultados e Métricas Obtidas

### Volumes Processados

- **35.736 clientes** únicos identificados e categorizados
- **134.396 pedidos** processados e analisados
- **12MB** de dados estruturados no banco SQLite
- **100% de integridade** referencial mantida

### Insights de Negócio Descobertos

#### Classificação TIERS dos Clientes

- **Super**: 14 clientes (>R$ 5.000/mês)
- **Ouro**: 5 clientes (R$ 2.000-5.000/mês)  
- **Prata**: 1 cliente (R$ 1.000-2.000/mês)
- **Básico**: Demais clientes (<R$ 1.000/mês)

#### Performance por Departamento

- **Eletrônicos**: Maior volume de vendas
- **Livros**: Melhor ticket médio
- **Som vs Papelaria**: Análise comparativa 2019-2020

#### Padrões Temporais
- **Sazonalidade** identificada por semestre
- **Frequência de compra** mapeada por cliente
- **Crescimento** departamental quantificado

---

## � Diferenciais Técnicos Implementados

### **1. Arquitetura Escalável**
- 📦 **Código modular** com funções reutilizáveis
- 🔄 **Pipeline idempotente** (pode ser re-executado)
- 📊 **Separação clara** entre ETL e Analytics

### **2. Qualidade de Código**
- 🧪 **Tratamento robusto** de exceções
- 📝 **Documentação inline** completa
- 🔍 **Logging estruturado** profissional

### **3. Business Intelligence Avançado**
- 🎯 **SQL complexo** com CTEs e Window Functions
- 📊 **Métricas KPI** automatizadas
- 🔄 **Análises reproduzíveis** e versionadas

### **4. Padrões Corporativos**
- 📋 **Sistema de auditoria** conforme especificação
- 🗃️ **Estrutura de dados** normalizada
- 📈 **Relatórios executivos** prontos para apresentação

---

## 🚀 Como Executar a Solução

### **Pré-requisitos:**
```bash
pip install pandas numpy matplotlib seaborn sqlite3 jupyter
```

### **Execução Sequencial:**

#### **1️⃣ Pipeline ETL (Obrigatório primeiro)**
```bash
jupyter notebook ETL.ipynb
```
**Resultado:** Dados processados + Banco SQLite + Log de auditoria

#### **2️⃣ Análises de Negócio** 
```bash
jupyter notebook Analise_dados.ipynb  
```

**Resultado:** 5 análises SQL + Insights + Classificação TIERS

### Arquivos Gerados

- `dados_analise.db` → Banco estruturado (4 tabelas)
- `log_de_rodadas` → Tabela de auditoria corporativa
- `*_processados.csv` → Datasets limpos para uso externo
- `integracao_log.txt` → Log textual da execução

---

## Competências Técnicas Demonstradas

### Engenharia de Dados

- Pipeline ETL completo e robusto
- Modelagem de dados relacional
- Otimização de performance de consultas
- Sistema de monitoramento e logs

### Análise de Dados

- SQL avançado (CTEs, Window Functions, Subqueries)
- Manipulação complexa com pandas/numpy
- Análise exploratória estruturada
- Métricas de negócio relevantes

### Business Intelligence

- Segmentação automática de clientes
- KPIs e dashboards analíticos  
- Análise temporal e sazonalidade
- Insights acionáveis para tomada de decisão

### Engenharia de Software

- Código limpo e documentado
- Tratamento de erros e exceções
- Padrões de logging corporativo
- Arquitetura modular e escalável

---

## Informações do Desenvolvedor

**Este projeto foi desenvolvido como demonstração técnica de competências em:**

- **Data Engineering** - Pipeline ETL robusto e escalável  
- **Business Intelligence** - Análises SQL avançadas  
- **Data Science** - Insights e segmentação de clientes  
- **Software Engineering** - Código e documentação

> *"Transformando dados brutos em insights de negócio através de engenharia de dados de qualidade empresarial"*

---

### Estatísticas do Projeto

- **500+ linhas** de código Python/SQL
- **5 análises** de negócio complexas  
- **4 tabelas** estruturadas no banco
- **35k+ registros** processados
- **100% cobertura** de requisitos técnicos
