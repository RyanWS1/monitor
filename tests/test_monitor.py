"""Testes unitários offline para parsing de preço e persistência SQLite."""

from pathlib import Path
import tempfile
import unittest

from monitor.coletores import extrair_preco_html, limpar_preco, parece_bloqueio_antibot
from monitor.storage import cadastrar_produto, inicializar_banco, listar_historico, registrar_leitura


class TestMonitor(unittest.TestCase):
    def test_limpar_preco_formato_br(self) -> None:
        self.assertEqual(limpar_preco("R$ 1.899,90"), 1899.90)
        self.assertEqual(limpar_preco("899,00"), 899.0)
        self.assertIsNone(limpar_preco("indisponivel"))

    def test_extrair_preco_html_kabum(self) -> None:
        html = "<html><body><h4 class='finalPrice'>R$ 2.450,00</h4></body></html>"
        self.assertEqual(extrair_preco_html(html, "kabum"), 2450.00)

    def test_detecta_bloqueio_antibot(self) -> None:
        self.assertTrue(parece_bloqueio_antibot(403, "Access Denied"))
        self.assertTrue(parece_bloqueio_antibot(200, "Please complete Cloudflare challenge"))
        self.assertFalse(parece_bloqueio_antibot(200, "<html><h4>R$ 500,00</h4></html>"))

    def test_ciclo_sqlite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "teste.db"
            inicializar_banco(db)
            pid = cadastrar_produto(db, "SSD 1TB", "kabum", "https://exemplo.com/ssd", 400.0)
            registrar_leitura(db, pid, 389.90, "ok", "Teste")
            hist = listar_historico(db)
            self.assertEqual(len(hist), 1)
            self.assertEqual(hist[0]["preco"], 389.90)


if __name__ == "__main__":
    unittest.main()
