from flask import Flask, render_template, request
from monitor import consultar_preco
app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def home():
    
    if request.method == 'POST':
        link_recebido = request.form['link']
        result = consultar_preco(link_recebido)
        return render_template('resultado.html', resultado=result)
    return render_template('index.html')

    

if __name__ == '__main__':
    app.run(debug=True)



