def esperar_e_clicar(driver, envelope):
    try:
        aguardar = WebDriverWait(driver, 10)
        elemento = aguardar.until(EC.element_to_be_clickable(envelope))
        return elemento
    except TimeoutException:
        print(f"Deu merda nessa bosta! O {envelope} n foi cliclável!")
        return None
botao_email = esperar_e_clicar(driver, alguma coisa)
num_tentativas = 0


num_tentativas = 0

while True:
    num_tentativas += 1
    campo_email = esperar_e_clicar(driver, (By.ID, "email"))

    if campo_email:
        campo_email.send_keys("ryanwegnerdesouza@gmail.com")
        break

    if num_tentativas <= 3:
        driver.refresh()
    else:
        print("Erro: O bot atingiu o limite de tentativas.")
        break


campo_senha = esperar_e_clicar(driver, (By.ID, "pass"))
if campo_senha:
    campo_senha.send_keys()


logar.click()
input("pressione Enter para encerrar")



dicionario = { 'mercado_livre' = {
    'nome_item' : '.poly-component__title-wrapper',
    'numero_decimal' : '.andes-money-amount',
    'nota' : '.poly-phrase-label',
},
'amazon' = {
    'nome_item' : 'h2.a-size-base-plus',
    'numero_decimal' : 'span.a-price span.a-offscreen',
    'nota' : 'span.a-icon-alt',
},
'kabum' = {
    'nome_item' : '.sc-d79c9c3f-0 nlmfp sc-27518a44-9 cqJZxw nameCard',
    'numero_decimal' : '.sc-57f0fd6e-2 cPTxjl priceCard',
    'nota' : '',
},
'magalu' = {
    'nome_item' : '.sc-ksCcjW bohfAy',
    'numero_decimal' : '.sc-fqkvVR kqgDtZ',
    'nota' : '.sc-gtJxfw bqrMZi',
},
'casas_bahia' = {
    'nome_item' : '.product-card__title',
    'numero_decimal' : '.product-card__highlight-price',
    'nota' : '.dsvia-rating product-card__rating css-1vyo8ca',
},
'pichau' = {
    'nome_item' : '.product_info_title-noMarginBottom',
    'numero_decimal' : '.price_vista',
    'nota' : '',
},
'americanas' = {
    'nome_item' : '.ProductCard_productName__mwx7Y',
    'numero_decimal' : '.ProductCard_productPrice__XFEqu',
    'nota' : '.avg-rating',
},
'netshoes' = {
    'nome_item' : '.card__description--name',
    'numero_decimal' : '.price',
    'nota' : '.card__description--stars',
},
'centauro' = {
    'nome_item' : '.Typographystyled__Simple-sc-bdxvrr-5 bpucZA ProductMainInfo-styled__Name-sc-5205fe51-0 jPkAaA',
    'numero_decimal' : '.Typographystyled__Paragraph-sc-bdxvrr-1 eFDcLB Price-styled__CurrentPrice-sc-f425a1c-4 hxqmwV',
    'nota' : '.ProductRating-styled__RatingContainer-sc-ad3b851e-0 jURSLT',
},
'havan' = {
    'nome_item' : '<div class="beon-showcase__item-title">'
    'numero_decimal' : '.value'
    'nota' : '<li class="detail-notaPercentual details-bind" data-value="88%">…</li>flex'
},
}