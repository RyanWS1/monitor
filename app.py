from flask import Flask, render_template, request
from monitor import decidir, primeira_raspagem, outras_quatro_raspagens

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def home():

    if request.method == 'POST':
        link_recebido = request.form['link']

        result = decidir(link_recebido)
        if not result:
            return "Site não suportado ou link inválido"

        dados_lista, site_origem = primeira_raspagem(*result)
        if not dados_lista:
            return "Não consegui extrair dados do produto"

        nome_para_busca = dados_lista[0][0]

        resultados_finais = outras_quatro_raspagens(
            nome_para_busca,
            site_origem,
            dados_lista
        )

        return render_template('resultado.html', resultado=resultados_finais)

    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)