#IMPORTAÇÕES
import requests
from bs4 import BeautifulSoup
import csv

#FUNÇÕES
def limpar_preco(preco_bruto):
    preco_limpo = preco_bruto.replace('Â', '').replace('£', '')
    numero_decimal = float(preco_limpo)
    return numero_decimal
def converter_nota(texto):
    mapeamento = {
        "One": 1,
        "Two": 2,
        "Three": 3,
        "Four": 4,
        "Five": 5
    }
    return mapeamento.get(texto, 0)
def buscar_pag(url):
    try:
        resposta = requests.get(url, timeout=5)
        resposta.raise_for_status()
        return resposta.text  
    except requests.exceptions.RequestException as erro:
        print(f"Erro na pagina {url}: {erro}")
        return None
def api_conversora(api):  
    try:
        resposta_api = requests.get(api, timeout=5)
        resposta_api.raise_for_status()
        print("API Online")
        dados = resposta_api.json()
        cotação = dados['GBPBRL']['bid']
        taxa_conversao = float(cotação)
        return taxa_conversao
    except requests.exceptions.RequestException as erro_api:
        print("API Offline:", erro_api)
        taxa_conversao = 1
        return taxa_conversao
def extrair_livros(html): 
    soup = BeautifulSoup(html, "html.parser")
    livros = soup.select(".product_pod")     
    lista_final = []

    for livro in livros: 
        #TÍTULO
        titulo = livro.select_one("h3 a")["title"]

        #PREÇO
        preco_bruto = livro.select_one(".price_color").get_text()
        preco_decimal= limpar_preco(preco_bruto)
        preco_decimal = preco_decimal * taxa_conversao
        preco_reais = round(preco_decimal, 2)

        #NOTA
        rating_tag = livro.select_one(".star-rating")
        nota = rating_tag["class"][1] 
        nota_numero = converter_nota(nota)

        #LISTA FINAL
        lista_final.append([titulo, preco_reais, nota_numero])

    return lista_final

#VARIÁVEIS
x = 1
api = "https://economia.awesomeapi.com.br/json/last/GBP-BRL"
taxa_conversao = api_conversora(api)

#INICIANDO CSV
with open('saida2.csv', 'w', newline='', encoding='utf-8-sig') as arquivo:
    escritor = csv.writer(arquivo, delimiter=';')
    escritor.writerow(['Título', 'Preço', 'Nota'])

    while True:
        url = f"https://books.toscrape.com/catalogue/page-{x}.html"
        teste = buscar_pag(url)

        if teste == None:
            break
        
        lista = extrair_livros(teste)
        for linha in lista:
            escritor.writerow(linha)

        print(x)
        print(lista)
        x = x + 1