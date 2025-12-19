import pandas as pd
import numpy as np
import json
import sqlite3
import os



def _carregar_dados_produtos(db_path="../data/ml_intelligence.db"):
    """
    Conecta ao banco SQLite e retorna todos os dados da tabela 'products'
    como um DataFrame do Pandas.
    """
    # Verifica se o arquivo existe para evitar erro genérico de SQL
    if not os.path.exists(db_path):
        print(f"❌ Erro: O arquivo '{db_path}' não foi encontrado.")
        print("Verifique se você está rodando o notebook na raiz do projeto.")
        return None

    conn = sqlite3.connect(db_path)
    try:
        # Lê a tabela inteira e converte para DataFrame
        df = pd.read_sql_query("SELECT * FROM products", conn)
        
        # Opcional: Converter colunas de data que vêm como string
        if 'last_updated' in df.columns:
            df['last_updated'] = pd.to_datetime(df['last_updated'])
            
        return df
    except Exception as e:
        print(f"Erro ao ler banco de dados: {e}")
        return None
    finally:
        conn.close()



def _carregar_dados_vendedor(db_path="../data/ml_intelligence.db"):
    """
    Conecta ao banco SQLite e retorna todos os dados da tabela 'products'
    como um DataFrame do Pandas.
    """
    # Verifica se o arquivo existe para evitar erro genérico de SQL
    if not os.path.exists(db_path):
        print(f"❌ Erro: O arquivo '{db_path}' não foi encontrado.")
        print("Verifique se você está rodando o notebook na raiz do projeto.")
        return None

    conn = sqlite3.connect(db_path)
    try:
        # Lê a tabela inteira e converte para DataFrame
        df = pd.read_sql_query("SELECT * FROM sellers", conn)
        
        # Opcional: Converter colunas de data que vêm como string
        if 'last_updated' in df.columns:
            df['last_updated'] = pd.to_datetime(df['last_updated'])
            
        return df
    except Exception as e:
        print(f"Erro ao ler banco de dados: {e}")
        return None
    finally:
        conn.close()

def carregar_dados():
    produtos_df = _carregar_dados_produtos()
    vendedores_df = _carregar_dados_vendedor()
    return [produtos_df, vendedores_df]

def parse_json_column(row, column_name, key_target=None):
    """
    Faz o parse seguro de colunas contendo strings JSON.
    Se key_target for fornecido, retorna apenas o valor daquela chave.
    Caso contrário, retorna o dicionário inteiro.
    """
    try:
        if pd.isna(row[column_name]):
            return None
        
        data = json.loads(row[column_name].replace("'", '"')) # Tratamento básico de aspas
        
        if key_target:
            # Tenta encontrar a chave (case insensitive)
            keys = {k.lower(): v for k, v in data.items()}
            return keys.get(key_target.lower())
        return data
    except:
        return None

def extract_last_category(row):
    """
    Extrai a categoria mais específica (folha) da árvore de categorias.
    """
    try:
        if pd.isna(row['categories_json']):
            return 'Outros'
        data = json.loads(row['categories_json'])
        # Retorna o último valor do dicionário (a categoria mais profunda)
        if data:
            return list(data.values())[-1]
        return 'Outros'
    except:
        return 'Outros'

def calculate_seller_strength(row):
    """
    Calcula uma pontuação numérica para a força do vendedor (Escala 0 a 5).
    
    5: Platinum / Loja Oficial (Domínio total)
    4: Gold (Alta força)
    3: MercadoLíder (Volume considerável)
    2: Sem Medalha mas Level 5 (Verde) -> Operação saudável, baixo volume
    1: Sem Medalha mas Level 3-4 (Amarelo) -> Operação média
    0: Sem Medalha e Level 1-2 (Vermelho) ou Novo -> Oportunidade/Vendedor Fraco
    """
    # Normaliza para string minúscula para busca de texto
    sales_level_str = str(row['sales_level']).lower().strip()
    
    # --- 1. Top Tier (Medalhas e Oficiais) ---
    if row['is_official_store'] == 1:
        return 5
    
    if 'platinum' in sales_level_str:
        return 5
    elif 'gold' in sales_level_str:
        return 4
    elif 'líder' in sales_level_str or 'lider' in sales_level_str:
        return 3
        
    # --- 2. Tier Sem Medalha (Termômetro "Level X") ---
    # O padrão esperado é "level 1", "level 5", etc.
    if 'level' in sales_level_str:
        if '5' in sales_level_str:
            return 2  # Termômetro Verde
        elif '4' in sales_level_str or '3' in sales_level_str:
            return 1  # Termômetro Amarelo/Verde Claro
        else:
            return 0  # Level 1 ou 2 (Vermelho/Laranja)
            
    # --- 3. Fallback (Caso não haja info de nível) ---
    # Se não tem medalha nem 'level' explícito, olhamos o histórico bruto
    try:
        hist = float(row['total_sales_history'])
        if hist > 100:
            return 1
    except:
        pass

    return 0


def prepare_market_data(df_products, df_sellers):
    """
    Função Mestra de Preparação.
    1. Faz merge com dados de vendedor.
    2. Limpa JSONs.
    3. Cria Features de Engenharia.
    """
    print("--- Iniciando Preparação dos Dados ---")
    
    # 1. Merge com Vendedores
    # Garante que seller_name é string para o merge
    df_products['seller_name'] = df_products['seller_name'].fillna('Desconhecido')
    df_sellers['seller_name'] = df_sellers['seller_name'].fillna('Desconhecido')
    
    # Remove duplicatas de vendedores para evitar explosão no join
    df_sellers = df_sellers.drop_duplicates(subset=['seller_name'])
    
    df_full = pd.merge(df_products, df_sellers, on='seller_name', how='left')
    
    # 2. Tratamento de Strings e JSONs
    # Extrair Modelo do JSON de especificações se a coluna 'model' estiver vazia
    df_full['model_extracted'] = df_full.apply(lambda x: parse_json_column(x, 'specifications_json', 'Modelo'), axis=1)
    df_full['model'] = df_full['model'].fillna(df_full['model_extracted'])
    
    # Extrair Categoria Final
    df_full['sub_category'] = df_full.apply(extract_last_category, axis=1)
    
    # 3. Engenharia de Features
    
    # A. Seller Strength (Força da Concorrência)
    # Preenche nulos de sales_level e is_official antes do calculo
    df_full['sales_level'] = df_full['sales_level'].fillna('Sem Medalha')
    df_full['is_official_store'] = df_full['is_official_store'].fillna(0)
    df_full['total_sales_history'] = df_full['total_sales_history'].fillna(0)
    
    df_full['seller_strength'] = df_full.apply(calculate_seller_strength, axis=1)
    
    # B. Métricas de Liquidez (Momentum)
    df_full['comments_last_90d'] = df_full['comments_last_90d'].fillna(0)
    
    # C. Risco do Produto (Qualidade)
    # Se a nota é baixa (<4.2)e tem volume de review, é risco.
    df_full['bad_product_risk'] = np.where(
        (df_full['reviews_rating_average'] < 4.2) & (df_full['reviews_rating_count'] > 3), 
        1, 0
    )

    # D. Estimativa de Vendas Recentes (Lógica Estrita Baseada no Item)
    # ----- OBSERVAÇÃO: ------ 
    #       Pode existir um erro sistêmico no cáculo de estimativa de vendas nos ultimos 90 dias,
    #       pois um mesmo comentário pode ser compartilhado entre vários vendedores que vendem o mesmíssimo produto.
    
    # 1. Garante que nulos sejam 0 para operações matemáticas
    df_full['comments_last_90d'] = df_full['comments_last_90d'].fillna(0)
    df_full['comments_total_available'] = df_full['comments_total_available'].fillna(0)
    df_full['sales_qty_search'] = df_full['sales_qty_search'].fillna(0)
    
    # 2. Cálculo do Multiplicador (Sales per Comment)
    # Se comments_total_available == 0, o multiplicador será NaN/Inf, mas a multiplicação final será por 0.
    # Criamos uma mask para operar apenas onde faz sentido
    has_comments = df_full['comments_total_available'] > 0
    
    df_full.loc[has_comments, 'sales_per_comment_ratio'] = (
        df_full.loc[has_comments, 'sales_qty_search'] / 
        df_full.loc[has_comments, 'comments_total_available']
    )
    df_full['sales_per_comment_ratio'] = df_full['sales_per_comment_ratio'].fillna(0)

    # 3. Cálculo Final da Estimativa
    df_full['estimated_sales_90d'] = (
        df_full['comments_last_90d'] * df_full['sales_per_comment_ratio']
    )
    
    # Trava Lógica Final: A estimativa recente não pode ser maior que o total histórico
    df_full['estimated_sales_90d'] = df_full[['estimated_sales_90d', 'sales_qty_search']].min(axis=1)    
    df_full['estimated_sales_90d'] = df_full['estimated_sales_90d'].fillna(0).astype(int)

    # D. Seleção de Colunas Finais
    cols_to_keep = [
        'ml_id', 'title', 'permalink', 'price_current', 'sales_qty_search', 
        'estimated_sales_90d',
        'reviews_rating_average', 'reviews_rating_count', 'ranking_search',
        'is_best_seller', 'is_full', 'sub_category', 'model', 
        'seller_name', 'seller_strength', 'bad_product_risk', 'search_term'
    ]
    
    df_final = df_full[cols_to_keep].copy()
    
    # Limpeza final de nulos 
    df_final = df_final.fillna(0)
        
    return df_final