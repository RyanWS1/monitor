from selenium import webdriver
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.options import Options

mapa_sites = {
    'mercado_livre': {
        'nome': '.poly-component__title-wrapper',
        'preco': '.andes-money-amount__fraction',
        'nota': '.poly-phrase-label'

    },
    'amazon': {
        'nome': 'h2.a-size-base-plus',
        'preco': 'span.a-price span.a-offscreen',
        'nota': 'span.a-icon-alt'
    
    },
    'kabum': {
        'nome': '.nameCard', # Simplificado para evitar classes dinâmicas
        'preco': '.priceCard',
        'nota': None
    },
    'magalu': {
        'nome': '[data-testid="product-title"]', # Seletor muito mais estável
        'preco': '[data-testid="price-value"]',
        'nota': '.sc-gtJxfw'
    },
    'casas_bahia': {
        'nome': '.product-card__title',
        'preco': '.product-card__highlight-price',
        'nota': '.product-card__rating'
    },
    'pichau': {
        'nome': '.product_info_title-noMarginBottom',
        'preco': '.price_vista',
        'nota': None
    },
    'americanas': {
        'nome': 'h2[class*="productName"]', # Busca parte do nome da classe
        'preco': 'span[class*="productPrice"]',
        'nota': '.avg-rating'
    },
    'netshoes': {
        'nome': '.card__description--name',
        'preco': '.price',
        'nota': '.card__description--stars'
    },
    'centauro': {
        'nome': '[data-testid="product-name"]',
        'preco': '[data-testid="price-current"]',
        'nota': '[data-testid="rating-container"]'
    },
    'havan': {
        'nome': '.beon-showcase__item-title', # Removido as tags HTML
        'preco': '.value',
        'nota': '.detail-notaPercentual'
    }
}



def limpar_preco(preco):
    preco_limpo = preco.replace('R', '').replace('$', '').replace('.', '').replace(',', '.')
    numero_decimal = float(preco_limpo)
    return numero_decimal


def consultar_preco(link_recebido):
    opcoes = Options()
    opcoes.binary_location = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
    driver = webdriver.Chrome(options=opcoes)
    url = link_recebido
    driver.get(url)
    vigia = WebDriverWait(driver, 10)
    vigia.until(EC.presence_of_element_located((By.CSS_SELECTOR, '.poly-component__title-wrapper')))
    html = driver.page_source
    soup = BeautifulSoup(html, 'html.parser')
    itens = soup.select(".ui-search-layout__item")
    lista_final = []
    item = itens[0]
    driver.quit()
    #NOME PRODUTO
    nome_item = item.select_one(".poly-component__title-wrapper").get_text()
    #PRECO
    preco = item.select_one(".andes-money-amount").get_text()
    numero_decimal = limpar_preco(preco)
    #NOTA
    nota = item.select_one(".poly-phrase-label")
    #LISTA FINAL  
    lista_final.append([nome_item, numero_decimal, nota])
    return lista_final
    return url





for site in mapa_sites:
    site_atual = site    
    if site in url:
        
    opcoes = Options()
    opcoes.binary_location = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
    driver = webdriver.Chrome(options=opcoes)
    url = link_recebido
    driver.get(url)
    vigia = WebDriverWait(driver, 10)
    seletor_nomes = mapa_sites[site_atual]['nome_item']
    vigia.until(EC.presence_of_element_located((By.CSS_SELECTOR, '.poly-component__title-wrapper')))
    html = driver.page_source
    soup = BeautifulSoup(html, 'html.parser')
    itens = soup.select(".ui-search-layout__item")
    lista_final = []
    item = itens[0]
    driver.quit()
    #NOME PRODUTO

    nome_item = item.select_one(".poly-component__title-wrapper").get_text()
    #PRECO
    seletor_preco = mapa_sites[site_atual]['preco']
    preco = item.select_one(seletor_preco).get_text()
    numero_decimal = limpar_preco(preco)
    #NOTA
    nota = item.select_one(".poly-phrase-label")
    #LISTA FINAL  
    lista_final.append([nome_item, numero_decimal, nota])        


