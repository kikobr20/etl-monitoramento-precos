from duckduckgo_search import DDGS
import pandas as pd
import sqlite3
import re
from datetime import datetime

# ==========================================
# PASSO 1: EXTRAÇÃO (Simulando uma pesquisa real)
# ==========================================
# O que um usuário digitaria no Google/DuckDuckGo?
termo_busca = "oferta placa mae b550 preço"

try:
    print("--------------------------------------------------")
    print(f"[{datetime.now().strftime('%H:%M:%S')}] INICIANDO PIPELINE DE BUSCA")
    print("--------------------------------------------------")
    print(f"1. Pesquisando por '{termo_busca}' na internet...")
    
    # Faz a pesquisa e pede os 10 primeiros resultados
    resultados = DDGS().text(termo_busca, max_results=10)
    
    if not resultados:
        raise ValueError("A pesquisa não retornou nenhum resultado.")

    # ==========================================
    # PASSO 2: TRANSFORMAÇÃO (Minerando o Texto com Regex)
    # ==========================================
    print("2. Garimpando os preços no meio dos textos dos sites...")
    
    linhas = []
    data_coleta = datetime.now().strftime('%Y-%m-%d')
    
    for res in resultados:
        titulo = res.get('title', '')
        texto_site = res.get('body', '')
        link = res.get('href', '')
        
        # A MÁGICA DO REGEX (Expressão Regular):
        # Essa fórmula procura o padrão "R$" seguido de números, pontos e vírgulas no meio do texto
        # Ex: Ele lê "Compre por R$ 1.500,00 hoje!" e extrai apenas "1.500,00"
        busca_preco = re.search(r'R\$\s?(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)', texto_site)
        
        # Só salvamos a linha se o robô encontrou um preço na descrição do site
        if busca_preco:
            preco_sujo = busca_preco.group(1)
            linhas.append({
                'data': data_coleta,
                'titulo_site': titulo,
                'preco_extraido': preco_sujo,
                'link': link
            })
            
    if len(linhas) == 0:
         raise ValueError("O robô leu as pesquisas, mas nenhum site colocou o preço explícito na descrição do Google.")
            
    # Coloca no Pandas para a limpeza final (Transformando "1.500,00" em 1500.00)
    df = pd.DataFrame(linhas)
    df['preco_limpo'] = df['preco_extraido'].str.replace('.', '', regex=False)
    df['preco_limpo'] = df['preco_limpo'].str.replace(',', '.', regex=False)
    df['preco_limpo'] = pd.to_numeric(df['preco_limpo'])
    
    print("\n--- OFERTAS ENCONTRADAS NA PESQUISA ---")
    print(df[['titulo_site', 'preco_limpo']])
    print("---------------------------------------\n")

    # ==========================================
    # PASSO 3: CARGA (Load)
    # ==========================================
    print("3. Salvando as ofertas encontradas no banco de dados...")
    
    conn = sqlite3.connect('meu_portfolio_hardware.db')
    df.to_sql('pesquisa_ofertas_web', conn, if_exists='append', index=False)
    conn.close()
    
    print(f"[{datetime.now().strftime('%H:%M:%S')}] SUCESSO: Robô de pesquisa finalizado!")
    print("--------------------------------------------------\n")

except Exception as e:
    print(f"\n[ERRO] O pipeline falhou: {e}\n")