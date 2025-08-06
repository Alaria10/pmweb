# 3.1) Quantidade de pedidos por cliente - Por semestre (apenas clientes que parcelaram)
query31 = """
SELECT 
    c.ID as id_cliente,
    c.NOME as nome_cliente,
    strftime('%Y', p.DT_PEDIDO) as ano,
    CASE 
        WHEN CAST(strftime('%m', p.DT_PEDIDO) AS INTEGER) <= 6 THEN '1º Semestre'
        ELSE '2º Semestre'
    END as semestre,
    COUNT(p.COD_PEDIDO) as quantidade_pedidos,
    ROUND(SUM(p.QUANTIDADE * p.VALOR_UNITARIO), 2) as valor_total,
    ROUND(AVG(p.QTD_PARCELAS), 1) as media_parcelas
FROM cadastros c
INNER JOIN pedidos p ON c.ID = p.COD_CLIENTE
WHERE p.QTD_PARCELAS > 1  -- Apenas clientes que parcelaram
GROUP BY c.ID, c.NOME, strftime('%Y', p.DT_PEDIDO), semestre
ORDER BY ano DESC, semestre, quantidade_pedidos DESC
LIMIT 15
"""

resultado31 = pd.read_sql_query(query31, conn)
print("=== ANÁLISE 3.1: Pedidos Semestrais (Clientes que Parcelaram) ===")
display(resultado31)

# 3.2) Ticket médio de cada cliente por ano e mês
query32 = """
SELECT 
    c.ID as id_cliente,
    c.NOME as nome_cliente,
    strftime('%Y', p.DT_PEDIDO) as ano,
    strftime('%m', p.DT_PEDIDO) as mes,
    COUNT(p.COD_PEDIDO) as total_pedidos,
    ROUND(AVG(p.QUANTIDADE * p.VALOR_UNITARIO), 2) as ticket_medio,
    ROUND(SUM(p.QUANTIDADE * p.VALOR_UNITARIO), 2) as valor_total_mes,
    ROUND(MIN(p.QUANTIDADE * p.VALOR_UNITARIO), 2) as menor_compra,
    ROUND(MAX(p.QUANTIDADE * p.VALOR_UNITARIO), 2) as maior_compra
FROM cadastros c
INNER JOIN pedidos p ON c.ID = p.COD_CLIENTE
WHERE p.DT_PEDIDO IS NOT NULL
GROUP BY c.ID, c.NOME, strftime('%Y', p.DT_PEDIDO), strftime('%m', p.DT_PEDIDO)
ORDER BY ano DESC, mes DESC, ticket_medio DESC
LIMIT 20
"""

resultado32 = pd.read_sql_query(query32, conn)
print("=== ANÁLISE 3.2: Ticket Médio por Cliente (Ano/Mês) ===")
display(resultado32)

# 3.3) Intervalo médio entre compras de cada cliente por ano
query33 = """
WITH pedidos_ordenados AS (
    SELECT 
        c.ID as id_cliente,
        c.NOME as nome_cliente,
        p.DT_PEDIDO,
        strftime('%Y', p.DT_PEDIDO) as ano,
        LAG(p.DT_PEDIDO) OVER (PARTITION BY c.ID ORDER BY p.DT_PEDIDO) as data_pedido_anterior,
        julianday(p.DT_PEDIDO) - julianday(LAG(p.DT_PEDIDO) OVER (PARTITION BY c.ID ORDER BY p.DT_PEDIDO)) as dias_entre_compras
    FROM cadastros c
    INNER JOIN pedidos p ON c.ID = p.COD_CLIENTE
    WHERE p.DT_PEDIDO IS NOT NULL
)
SELECT 
    id_cliente,
    nome_cliente,
    ano,
    COUNT(*) as total_pedidos_ano,
    ROUND(AVG(dias_entre_compras), 1) as intervalo_medio_dias,
    ROUND(MIN(dias_entre_compras), 1) as menor_intervalo,
    ROUND(MAX(dias_entre_compras), 1) as maior_intervalo,
    CASE 
        WHEN AVG(dias_entre_compras) <= 30 THEN 'Frequente (≤30 dias)'
        WHEN AVG(dias_entre_compras) <= 90 THEN 'Regular (31-90 dias)'
        WHEN AVG(dias_entre_compras) <= 180 THEN 'Ocasional (91-180 dias)'
        ELSE 'Esporádico (>180 dias)'
    END as perfil_frequencia
FROM pedidos_ordenados
WHERE dias_entre_compras IS NOT NULL
GROUP BY id_cliente, nome_cliente, ano
ORDER BY ano DESC, intervalo_medio_dias ASC
LIMIT 20
"""

resultado33 = pd.read_sql_query(query33, conn)
print("=== ANÁLISE 3.3: Intervalo Médio entre Compras por Ano ===")
display(resultado33)

# 3.4) Classificação de clientes em TIERS por valor de compras mensal
query34 = """
SELECT 
    c.ID as id_cliente,
    c.NOME as nome_cliente,
    strftime('%Y', p.DT_PEDIDO) as ano,
    strftime('%m', p.DT_PEDIDO) as mes,
    ROUND(SUM(p.QUANTIDADE * p.VALOR_UNITARIO), 2) as valor_mensal,
    COUNT(p.COD_PEDIDO) as pedidos_mes,
    CASE 
        WHEN SUM(p.QUANTIDADE * p.VALOR_UNITARIO) >= 5000 THEN 'Super'
        WHEN SUM(p.QUANTIDADE * p.VALOR_UNITARIO) >= 2000 THEN 'Ouro'
        WHEN SUM(p.QUANTIDADE * p.VALOR_UNITARIO) >= 1000 THEN 'Prata'
        ELSE 'Básico'
    END as tier_cliente
FROM cadastros c
INNER JOIN pedidos p ON c.ID = p.COD_CLIENTE
WHERE p.DT_PEDIDO IS NOT NULL
GROUP BY c.ID, c.NOME, strftime('%Y', p.DT_PEDIDO), strftime('%m', p.DT_PEDIDO)
ORDER BY ano DESC, mes DESC, valor_mensal DESC
LIMIT 20
"""

resultado34 = pd.read_sql_query(query34, conn)
print("=== ANÁLISE 3.4: Classificação TIERS por Valor Mensal ===")
display(resultado34)

print("\n=== Resumo por TIER ===")
tier_stats = resultado34['tier_cliente'].value_counts()
print(tier_stats)

# 3.5) Comparativo percentual entre 2019 e 2020 para Som e Papelaria
query35 = """
WITH vendas_por_ano AS (
    SELECT 
        p.DEPTO,
        strftime('%Y', p.DT_PEDIDO) as ano,
        COUNT(p.COD_PEDIDO) as total_pedidos,
        ROUND(SUM(p.QUANTIDADE * p.VALOR_UNITARIO), 2) as valor_total
    FROM pedidos p
    WHERE p.DEPTO IN ('Som', 'Papelaria')
    AND strftime('%Y', p.DT_PEDIDO) IN ('2019', '2020')
    AND p.DT_PEDIDO IS NOT NULL
    GROUP BY p.DEPTO, strftime('%Y', p.DT_PEDIDO)
),
vendas_pivot AS (
    SELECT 
        DEPTO,
        SUM(CASE WHEN ano = '2019' THEN valor_total ELSE 0 END) as valor_2019,
        SUM(CASE WHEN ano = '2020' THEN valor_total ELSE 0 END) as valor_2020,
        SUM(CASE WHEN ano = '2019' THEN total_pedidos ELSE 0 END) as pedidos_2019,
        SUM(CASE WHEN ano = '2020' THEN total_pedidos ELSE 0 END) as pedidos_2020
    FROM vendas_por_ano
    GROUP BY DEPTO
)
SELECT 
    DEPTO as departamento,
    valor_2019,
    valor_2020,
    pedidos_2019,
    pedidos_2020,
    ROUND(valor_2020 - valor_2019, 2) as variacao_absoluta,
    ROUND(
        CASE 
            WHEN valor_2019 > 0 THEN ((valor_2020 - valor_2019) / valor_2019) * 100
            ELSE 0 
        END, 2
    ) as variacao_percentual,
    CASE 
        WHEN valor_2020 > valor_2019 THEN 'Crescimento'
        WHEN valor_2020 < valor_2019 THEN 'Queda'
        ELSE 'Estável'
    END as tendencia
FROM vendas_pivot
ORDER BY variacao_percentual DESC
"""

resultado35 = pd.read_sql_query(query35, conn)
print("=== ANÁLISE 3.5: Comparativo Som vs Papelaria (2019 vs 2020) ===")
display(resultado35)
