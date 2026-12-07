from selenium import webdriver
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.options import Options
import random
import undetected_chromedriver as uc
import time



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
produto = {
   'kabum': {
        'nome': '.nameCard', # Simplificado para evitar classes dinâmicas
        'preco': '.priceCard',
        'nota': None,
        'link': 'https://www.kabum.com.br/',
        'barra': '[data-testid="searchbar-search-input"]',
        'grade' : '.productCard'}}

def limpar_preco(preco):
    preco_limpo = preco.replace('R', '').replace('$', '').replace('.', '').replace(',', '.')
    numero_decimal = float(preco_limpo)
    return numero_decimal

def user_agent_random():
    return random.choice(USER_AGENTS)

def criar_driver():
    options = uc.ChromeOptions()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--start-maximized")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    driver = uc.Chrome(options=options)
    driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {
            "source": """
            Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
            Object.defineProperty(navigator, 'languages', {get: () => ['pt-BR', 'pt']});
            Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
            """
        },
    )
    return driver

def primeira_raspagem(link_recebido):
    
    lista_final = []
    opcoes = Options()
    #opcoes.binary_location = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
    #opcoes.add_argument(f"user-agent={user_agent_random()}")
    #opcoes.add_argument("--disable-blink-features=AutomationControlled")
    #opcoes.add_argument("--start-maximized")
    driver = criar_driver()
    driver.get(link_recebido)
    time.sleep(6)
    #vigia = WebDriverWait(driver, 10)
    #vigia.until(EC.presence_of_element_located((By.CSS_SELECTOR, produto['kabum']['nome'])))
    html = driver.page_source
    soup = BeautifulSoup(html, 'html.parser')
    
    #NOME PRODUTO
    seletor_nome = produto['kabum']['nome']

    nome_tag = soup.select_one(seletor_nome)
    if not nome_tag:
        print(f"[ERRO] Nome não encontrado em {'kabum'}")
        return None
    nome_item = nome_tag.get_text()
    
    #PRECO
    seletor_preco = produto['kabum']['preco']

    preco_tag = soup.select_one(seletor_preco)

    if not preco_tag:
        print(f"[ERRO] Preço não encontrado em {'kabum'}")
        print(f"Seletor: {seletor_preco}")
        
        return None
    preco = preco_tag.get_text() 
    numero_decimal = limpar_preco(preco)    

    #NOTA
    seletor_nota = produto['kabum']['nota']
    nota_tag = soup.select_one(seletor_nota)
    nota_item = nota_tag.get_text()

    
    #LISTA FINAL  
    
    lista_final.append([nome_item, numero_decimal, nota_item])
    return lista_final