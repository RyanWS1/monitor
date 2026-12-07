"""CLI principal do monitor de preços de hardware."""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from dotenv import load_dotenv

from monitor.coletores import LOJAS_SUPORTADAS, coletar_preco
from monitor.storage import (
    cadastrar_produto,
    inicializar_banco,
    listar_historico,
    listar_produtos_ativos,
    registrar_leitura,
)

load_dotenv()
DEFAULT_DB = Path(os.getenv("MONITOR_DB_PATH", "data/monitor.db"))


def cmd_init(db_path: Path) -> None:
    inicializar_banco(db_path)
    print(f"Banco inicializado em: {db_path}")


def cmd_add(db_path: Path, args: argparse.Namespace) -> None:
    inicializar_banco(db_path)
    pid = cadastrar_produto(db_path, args.nome, args.loja, args.url, args.alvo)
    print(f"Produto #{pid} cadastrado: {args.nome} ({args.loja}) | Alvo: R$ {args.alvo:.2f}")


def cmd_check(db_path: Path) -> None:
    inicializar_banco(db_path)
    produtos = listar_produtos_ativos(db_path)
    if not produtos:
        print("Nenhum produto ativo cadastrado. Use o comando 'add' primeiro.")
        return

    for prod in produtos:
        res = coletar_preco(prod["url"], prod["loja"])
        registrar_leitura(db_path, prod["id"], res.preco, res.status, res.detalhe)

        if res.status == "ok" and res.preco is not None:
            aviso = " [ABAIXO DO ALVO!]" if res.preco <= prod["preco_alvo"] else ""
            print(f"[OK] {prod['nome']} ({prod['loja']}): R$ {res.preco:.2f}{aviso}")
        else:
            print(f"[{res.status.upper()}] {prod['nome']} ({prod['loja']}): {res.detalhe}")


def cmd_history(db_path: Path, limite: int) -> None:
    inicializar_banco(db_path)
    linhas = listar_historico(db_path, limite=limite)
    if not linhas:
        print("Nenhuma coleta registrada ainda.")
        return

    for row in linhas:
        preco_txt = f"R$ {row['preco']:.2f}" if row["preco"] is not None else "-"
        print(
            f"{row['coletado_em']} | {row['loja']:<12} | {row['nome'][:28]:<28} "
            f"| {row['status']:<14} | {preco_txt:<10} | {row['detalhe']}"
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Monitor de preços de hardware")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="Caminho do SQLite")
    sub = parser.add_subparsers(dest="comando")

    sub.add_parser("init", help="Inicializa o banco SQLite")

    p_add = sub.add_parser("add", help="Cadastra um produto para monitorar")
    p_add.add_argument("--nome", required=True)
    p_add.add_argument("--loja", required=True, choices=LOJAS_SUPORTADAS)
    p_add.add_argument("--url", required=True)
    p_add.add_argument("--alvo", required=True, type=float, help="Preço-alvo em BRL")

    sub.add_parser("check", help="Executa uma rodada de verificação")

    p_hist = sub.add_parser("history", help="Lista histórico recente")
    p_hist.add_argument("--limite", type=int, default=20)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.comando == "init":
        cmd_init(args.db)
    elif args.comando == "add":
        cmd_add(args.db, args)
    elif args.comando == "check":
        cmd_check(args.db)
    elif args.comando == "history":
        cmd_history(args.db, args.limite)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
