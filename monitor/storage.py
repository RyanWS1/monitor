"""Camada simples de persistência em SQLite para o histórico de preços."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator


def _agora_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@contextmanager
def conectar(db_path: Path) -> Iterator[sqlite3.Connection]:
    """Abre conexão SQLite garantindo commit/rollback e fechamento ao sair."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def inicializar_banco(db_path: Path) -> None:
    """Cria as tabelas base caso ainda não existam."""
    with conectar(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS produtos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                loja TEXT NOT NULL,
                url TEXT NOT NULL UNIQUE,
                preco_alvo REAL NOT NULL,
                ativo INTEGER NOT NULL DEFAULT 1,
                criado_em TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS historico_precos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                produto_id INTEGER NOT NULL,
                preco REAL,
                status TEXT NOT NULL,
                detalhe TEXT,
                coletado_em TEXT NOT NULL,
                FOREIGN KEY (produto_id) REFERENCES produtos(id)
            );
            """
        )


def cadastrar_produto(
    db_path: Path,
    nome: str,
    loja: str,
    url: str,
    preco_alvo: float,
) -> int:
    """Insere um novo produto para monitoramento e retorna o ID."""
    with conectar(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO produtos (nome, loja, url, preco_alvo, criado_em)
            VALUES (?, ?, ?, ?, ?)
            """,
            (nome.strip(), loja.strip().lower(), url.strip(), preco_alvo, _agora_iso()),
        )
        return int(cur.lastrowid)


def listar_produtos_ativos(db_path: Path) -> list[sqlite3.Row]:
    """Retorna todos os produtos marcados como ativos."""
    with conectar(db_path) as conn:
        return conn.execute(
            "SELECT * FROM produtos WHERE ativo = 1 ORDER BY id"
        ).fetchall()


def registrar_leitura(
    db_path: Path,
    produto_id: int,
    preco: float | None,
    status: str,
    detalhe: str = "",
) -> None:
    """Salva uma tentativa de coleta (sucesso, bloqueio anti-bot ou erro)."""
    with conectar(db_path) as conn:
        conn.execute(
            """
            INSERT INTO historico_precos (produto_id, preco, status, detalhe, coletado_em)
            VALUES (?, ?, ?, ?, ?)
            """,
            (produto_id, preco, status, detalhe, _agora_iso()),
        )


def listar_historico(db_path: Path, limite: int = 20) -> list[sqlite3.Row]:
    """Lista as últimas coletas cruzando com o nome e loja do produto."""
    with conectar(db_path) as conn:
        return conn.execute(
            """
            SELECT p.nome, p.loja, p.preco_alvo, h.preco, h.status, h.detalhe, h.coletado_em
            FROM historico_precos h
            JOIN produtos p ON p.id = h.produto_id
            ORDER BY h.id DESC
            LIMIT ?
            """,
            (limite,),
        ).fetchall()
