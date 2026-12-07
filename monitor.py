from selenium import webdriver
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.options import Options
import random

USER_AGENTS = [
    # Chrome Windows
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 11.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",

    # Brave
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 Brave/119.0.0.0",
    "Mozilla/5.0 (Windows NT 11.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 Brave/122.0.0.0",

    # Firefox
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Windows NT 11.0; Win64; x64; rv:122.0) Gecko/20100101 Firefox/122.0",

    # Edge
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
]

mapa_produtos = {
    'mercadolivre': {
        'nome': 'h1',
        'preco': '.andes-money-amount__fraction',
        'nota': '.ui-pdp-review__rating'

    },
    'amazon': {
        'nome': '#productTitle',
        'preco': '.a-offscreen',
        'nota': 'span.a-icon-alt'

    },
    'kabum': {
        'nome': 'h1',
        'preco': 'h4',
        'nota': None

    },
    'magalu': {
        'nome': '[data-testid="heading"]', 
        'preco': '[data-testid="price-value-integer"]',
        'nota': '[data-testid="rating-label"]'

    },
    'pichau': {
        'nome': 'h1[data-cy="product-page-title"]',
        'preco': '.price_vista',
        'nota': '.overallRating'
        
    }
}
mapa_sites = {
    'mercadolivre': {
        'nome': '.poly-component__title-wrapper',
        'preco': '.andes-money-amount__fraction',
        'nota': '.poly-phrase-label',
        'link': 'https://www.mercadolivre.com.br/',
        'barra': 'input[name="as_word"]',
        'grade' : '.ui-search-layout__item'

    },
    'amazon': {
        'nome': 'h2.a-size-base-plus',
        'preco': 'span.a-price span.a-offscreen',
        'nota': 'span.a-icon-alt',
        'link': 'https://www.amazon.com.br/',
        'barra': '#twotabsearchtextbox',
        'grade' : 'div[data-component-type="s-search-result"]'

    },
    'kabum': {
        'nome': '.nameCard', # Simplificado para evitar classes dinâmicas
        'preco': '.priceCard',
        'nota': None,
        'link': 'https://www.kabum.com.br/',
        'barra': '[data-testid="searchbar-search-input"]',
        'grade' : '.productCard'

    },
    'magalu': {
        'nome': '[data-testid="product-title"]', # Seletor muito mais estável
        'preco': '[data-testid="price-value"]',
        'nota': '.sc-gtJxfw',
        'link': 'https://www.magazineluiza.com.br/',
        'barra': '[data-testid="header-search-input"]',
        'grade' : 'li[data-testid="product-card"]'

    },
    'pichau': {
        'nome': '.product_info_title-noMarginBottom',
        'preco': '.price_vista',
        'nota': None,
        'link': 'https://www.pichau.com.br/',
        'barra': 'input[placeholder*="O que você está procurando?"]',
        'grade' : '[data-cy="product-card"]'

    }
}

def user_agent_random():
    return random.choice(USER_AGENTS)

def limpar_preco(preco):
    preco_limpo = preco.replace('R', '').replace('$', '').replace('.', '').replace(',', '.')
    numero_decimal = float(preco_limpo)
    return numero_decimal

def decidir(link_recebido):
  
    url = link_recebido.lower()  #recebido la no flask
    for site in mapa_produtos:
        if site in url:
            return site, url #return o site e o url pra proxima func executar o link recebido e que seletores css usar nesse link
    print("Escreve um krl de site que eu tenha raspado, por favor!")
    return None

def primeira_raspagem(site, url):
    lista_final = []
    opcoes = Options()
    opcoes.binary_location = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
    opcoes.add_argument(f"user-agent={user_agent_random()}")
    opcoes.add_argument("--disable-blink-features=AutomationControlled")
    opcoes.add_argument("--start-maximized")
    driver = webdriver.Chrome(options=opcoes)
    driver.get(url)
    vigia = WebDriverWait(driver, 10)
    site_atual = site
    vigia.until(EC.presence_of_element_located((By.CSS_SELECTOR, mapa_sites[site_atual]['barra'])))
    html = driver.page_source
    soup = BeautifulSoup(html, 'html.parser')
    
    #NOME PRODUTO
    seletor_nome = mapa_produtos[site_atual]['nome']

    nome_tag = soup.select_one(seletor_nome)
    if not nome_tag:
        print(f"[ERRO] Nome não encontrado em {site_atual}")
        return None, site_atual

    nome_item = nome_tag.get_text()
    
    #PRECO
    seletor_preco = mapa_produtos[site_atual]['preco']

    preco_tag = soup.select_one(seletor_preco)

    if not preco_tag:
        print(f"[ERRO] Preço não encontrado em {site_atual}")
        print(f"Seletor: {seletor_preco}")
        driver.quit()
        return None, site_atual

    preco = preco_tag.get_text() 
    numero_decimal = limpar_preco(preco)    

    #NOTA
    seletor_nota = mapa_produtos[site_atual]['nota']
    nota_tag = soup.select_one(seletor_nota)
    nota_item = nota_tag.get_text() if nota_tag else None

    nota_item = nota_tag.get_text()
    #LISTA FINAL  
    driver.quit()
    lista_final.append([nome_item, numero_decimal, nota_item])
    return lista_final, site_atual
    

def outras_quatro_raspagens(nome_produto, site_atual, lista_final):
    lista_de_sites = list(mapa_sites.keys())
    x = 0
    opcoes = Options()
    opcoes.binary_location = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
    opcoes.add_argument(f"user-agent={user_agent_random()}")
    opcoes.add_argument("--disable-blink-features=AutomationControlled")
    opcoes.add_argument("--start-maximized")
    driver = webdriver.Chrome(options=opcoes)
    while x < len(lista_de_sites):
        site = lista_de_sites[x]
        site_usado = site_atual
        lista_de_sites = list(mapa_sites.keys())
        site = lista_de_sites[x]
        if site != site_usado:
            url = mapa_sites[site]['link']
            seletor_barra = mapa_sites[site]['barra']
            driver.get(url)
            vigia = WebDriverWait(driver, 10) 
            vigia.until(EC.presence_of_element_located((By.CSS_SELECTOR, seletor_barra)))
            campo_busca = driver.find_element(By.CSS_SELECTOR, seletor_barra)
            campo_busca.click()
            campo_busca.send_keys(nome_produto, Keys.ENTER)
            seletor_preco = mapa_produtos[site_atual]['preco']
            vigia.until(EC.presence_of_element_located((By.CSS_SELECTOR, seletor_preco)))  
            html = driver.page_source
            soup = BeautifulSoup(html, 'html.parser')
            seletor_grade = mapa_sites[site]['grade']
            itens = soup.select(seletor_grade)
            if itens:
                item = itens[0]
            else:
                print(f"Nada encontrado no site {site}")
           
            #NOME PRODUTO
            seletor_nome = mapa_sites[site]['nome']
            nome_item = item.select_one(seletor_nome).get_text()
            #PRECO
            # PREÇO (com proteção)
            seletor_preco = mapa_sites[site_atual]['preco']
            preco_tag = item.select_one(seletor_preco)

            if not preco_tag:
                print(f"[ERRO] Preço não encontrado em {site_atual}")
                print(f"Seletor usado: {seletor_preco}")
                driver.quit()
                return None, site_atual

            preco = preco_tag.get_text()
            numero_decimal = limpar_preco(preco)
            
            #NOTA
            seletor_nota = mapa_sites[site]['nota']
            if seletor_nota:
                nota = item.select_one(seletor_nota)
                nota = nota.get_text() if nota else None
            else:
                nota = None
            #LISTA FINAL  
            lista_final.append([nome_item, numero_decimal, nota])        
        if x == 5: 
            break
        x += 1
    driver.quit()
    return lista_final

