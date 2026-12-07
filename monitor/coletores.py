"""Coletores por loja com detecção explícita de bloqueio anti-bot."""

from __future__ import annotations

import re
from dataclasses import dataclass

import httpx
from bs4 import BeautifulSoup

LOJAS_SUPORTADAS = ("kabum", "pichau", "amazon", "mercadolivre")

# Seletores simples para extrair preço quando a página responde HTML direto
SELETORES_PRECO = {
    "kabum": ["h4.finalPrice", "[class*='finalPrice']"],
    "pichau": ["div[class*='price']", "span[class*='price']"],
    "amazon": ["span.a-price span.a-offscreen", "#priceblock_ourprice"],
    "mercadolivre": ["span.andes-money-amount__fraction"],
}


@dataclass
class ResultadoColeta:
    status: str  # "ok", "bloqueado", "nao_encontrado", "erro"
    preco: float | None = None
    detalhe: str = ""


def limpar_preco(texto: str) -> float | None:
    """Converte string no padrão 'R$ 1.299,90' ou '1299.90' para float."""
    if not texto:
        return None
    limpo = re.sub(r"[^\d,\.]", "", texto.strip())
    if not limpo:
        return None

    # Trata formato brasileiro (milhar com ponto e decimal com vírgula)
    if "," in limpo:
        limpo = limpo.replace(".", "").replace(",", ".")
    elif limpo.count(".") > 1:
        limpo = limpo.replace(".", "")

    try:
        return float(limpo)
    except ValueError:
        return None


def extrair_preco_html(html: str, loja: str) -> float | None:
    """Tenta localizar o preço no HTML usando os seletores conhecidos da loja."""
    soup = BeautifulSoup(html, "html.parser")
    for seletor in SELETORES_PRECO.get(loja, []):
        el = soup.select_one(seletor)
        if el:
            valor = limpar_preco(el.get_text())
            if valor is not None:
                return valor
    return None


def parece_bloqueio_antibot(status_code: int, html: str) -> bool:
    """Identifica respostas comuns de WAF/CAPTCHA sem tentar burlar a proteção."""
    if status_code in (403, 429, 503):
        return True
    texto = html.lower()
    sinais = ("captcha", "cloudflare", "access denied", "bot detection", "cf-chl")
    return any(sinal in texto for sinal in sinais)


def coletar_preco(url: str, loja: str, timeout: float = 15.0) -> ResultadoColeta:
    """Faz requisição HTTP simples; se a loja bloquear, registra e encerra limpo."""
    loja_norm = loja.strip().lower()
    if loja_norm not in LOJAS_SUPORTADAS:
        return ResultadoColeta(status="erro", detalhe=f"Loja não suportada: {loja}")

    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; MonitorHardwareEstudo/0.1)",
        "Accept-Language": "pt-BR,pt;q=0.9",
    }

    try:
        resp = httpx.get(url, headers=headers, timeout=timeout, follow_redirects=True)
    except httpx.HTTPError as exc:
        return ResultadoColeta(status="erro", detalhe=f"Falha de rede: {exc}")

    if parece_bloqueio_antibot(resp.status_code, resp.text):
        return ResultadoColeta(
            status="bloqueado",
            detalhe=f"HTTP {resp.status_code} - bloqueio anti-bot detectado",
        )

    if resp.status_code >= 400:
        return ResultadoColeta(status="erro", detalhe=f"HTTP {resp.status_code}")

    preco = extrair_preco_html(resp.text, loja_norm)
    if preco is None:
        return ResultadoColeta(
            status="nao_encontrado",
            detalhe="HTML recebido, mas seletor de preço não encontrado",
        )

    return ResultadoColeta(status="ok", preco=preco, detalhe="Coleta direta")
