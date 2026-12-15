"""CLI do ARA 595 Esoterismo & Bem-estar."""
import argparse
import json
import sys
from datetime import date

from . import core, server


def _imprimir(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="ara595",
        description="ARA 595 Esoterismo & Bem-estar — rituais, autoconhecimento "
                    "e práticas de bem-estar, 100% local. " + core.RESSALVA)
    p.add_argument("--version", action="version", version=f"ara595 {core.VERSAO}")
    sub = p.add_subparsers(dest="comando")
    sub.add_parser("demo", help="demonstração determinística offline (dados fictícios)")
    g = sub.add_parser("grafico", help="gera o SVG de minutos por prática e ritmo semanal")
    g.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
    s = sub.add_parser("serve", help="sobe a interface web local (mesa com vela e diário)")
    s.add_argument("--porta", type=int, default=server.PORTA)
    a = sub.add_parser("analisar", help="analisa práticas + diário de um JSON")
    a.add_argument("arquivo", help="JSON {praticas, diario, meta_semanal}")
    a.add_argument("--referencia", default=None,
                   help="data de referência AAAA-MM-DD (padrão: a do arquivo ou hoje)")
    args = p.parse_args(argv)
    try:
        if args.comando in (None, "demo"):
            _imprimir(core.demo())
        elif args.comando == "grafico":
            with open(args.arquivo, "w", encoding="utf-8") as arq:
                arq.write(core.grafico_svg())
            print(f"gráfico gravado em {args.arquivo}")
        elif args.comando == "serve":
            server.servir(args.porta)
        elif args.comando == "analisar":
            dados = core.carregar_json(args.arquivo)
            referencia = args.referencia or dados.get("referencia") \
                or date.today().isoformat()
            _imprimir(core.analisar(dados, referencia))
    except (core.ErroBemEstar, OSError, KeyError, ValueError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
