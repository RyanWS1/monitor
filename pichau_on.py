from flask import Flask, render_template, request
from pichau import primeira_raspagem

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def home():

    if request.method == 'POST':
        link_recebido = request.form['link']
        resultados_finais = primeira_raspagem(link_recebido)
        return render_template('resultado.html', resultado=resultados_finais)

    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)