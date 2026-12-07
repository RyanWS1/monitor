# Monitor de Preços de Hardware (`monitor`)

> **English Summary:** A Python CLI and SQLite price-tracking prototype for Brazilian tech retailers (KaBuM!, Pichau, Amazon BR, and Mercado Livre), featuring per-store HTML parsers, price-target checks, and explicit anti-bot block logging.

---

## O que o projeto faz

Protótipo em Python criado para monitorar preços de peças de hardware em lojas brasileiras (**KaBuM!**, **Pichau**, **Amazon** e **Mercado Livre**), registrar o histórico em SQLite e sinalizar quando um item atinge o preço-alvo.

> **Nota sobre limitações atuais:** Grandes varejistas utilizam proteção anti-bot (WAF/Cloudflare/CAPTCHA) que frequentemente retorna `HTTP 403` ou `429` para requisições HTTP diretas. Este projeto **não** implementa bypass de CAPTCHA ou proteção anti-bot; quando detecta bloqueio, registra o status `bloqueado` no histórico de forma transparente.

---

## Tecnologias utilizadas

- **Python 3.10+**
- **httpx** e **BeautifulSoup4** para requisições e parsing HTML.
- **SQLite** (`sqlite3`) para armazenamento local de produtos e histórico.
- **python-dotenv** para configuração via `.env`.
- **unittest** para testes offline.

---

## Estrutura básica de pastas

```text
monitor/
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
├── monitor/
│   ├── __init__.py
│   ├── coletores.py   # Parsers por loja e detecção de bloqueio anti-bot
│   ├── storage.py     # Camada SQLite (produtos e histórico de preços)
│   └── main.py        # CLI (init, add, check, history)
└── tests/
    └── test_monitor.py
```

---

## Instalação e execução local

```bash
# 1. Clonar o repositório
git clone https://github.com/RyanWS1/monitor.git
cd monitor

# 2. Criar ambiente virtual e instalar dependências
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt

# 3. Configurar variáveis de ambiente
copy .env.example .env

# 4. Inicializar banco, cadastrar item e testar
python -m monitor.main init
python -m monitor.main add --nome "SSD NVMe 1TB" --loja kabum --url "https://www.kabum.com.br/..." --alvo 420
python -m monitor.main check
python -m monitor.main history

# 5. Rodar testes unitários
python -m unittest discover -s tests
```

---

## Funcionalidades implementadas e próximos passos

**Já implementado:**
- Cadastro de produtos com preço-alvo e histórico em SQLite.
- Parsers por loja (`kabum`, `pichau`, `amazon`, `mercadolivre`) e limpeza de preços em BRL.
- Detecção e registro limpo de bloqueios anti-bot (`403`/`429`/challenges).
- Testes unitários offline.

**Próximos passos:**
- Integração com APIs oficiais de marketplaces/afiliados onde disponíveis (ex.: Mercado Livre API) para evitar dependência de scraping HTML.
- Envio opcional de alertas via Telegram quando `preco <= preco_alvo`.
