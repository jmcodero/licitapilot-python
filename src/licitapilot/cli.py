"""CLI de LicitaPilot.

    licitapilot tenders --cpv 45 --province Madrid
    licitapilot vencimientos --sector 45
    licitapilot baja --cpv 45
    licitapilot ranking obras
    licitapilot matches            # requiere LICITAPILOT_API_KEY

La clave se lee de --api-key o de la variable de entorno LICITAPILOT_API_KEY.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

from . import __version__
from .client import LicitaPilot
from .exceptions import LicitaPilotError


def _eur(n) -> str:
    if n is None:
        return "—"
    try:
        return f"{float(n):,.0f} €".replace(",", ".")
    except (TypeError, ValueError):
        return str(n)


def _print_tenders(page) -> None:
    if not len(page):
        print("Sin resultados.")
        return
    for t in page:
        cpv = f" · CPV {t.cpv}" if t.cpv else ""
        prov = f" · {t.province}" if t.province else ""
        print(f"[{t.id}] {t.title or '(sin título)'}")
        print(f"      {_eur(t.budget_amount)}{prov}{cpv} · {t.contracting_authority or '—'}")
        if t.url:
            print(f"      {t.url}")
    print(f"\n{len(page)} de {page.total} resultado(s).")


def main(argv=None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    parser = argparse.ArgumentParser(prog="licitapilot", description="Cliente de la API de LicitaPilot.")
    parser.add_argument("--version", action="version", version=f"licitapilot {__version__}")
    parser.add_argument("--api-key", default=os.environ.get("LICITAPILOT_API_KEY"),
                        help="Clave lp_live_… (o variable LICITAPILOT_API_KEY).")
    parser.add_argument("--json", action="store_true", help="Salida en JSON crudo.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_t = sub.add_parser("tenders", help="Lista licitaciones.")
    p_t.add_argument("--cpv")
    p_t.add_argument("--province")
    p_t.add_argument("--state", default="open", choices=["open", "awarded", "all"])
    p_t.add_argument("--limit", type=int, default=20)

    p_v = sub.add_parser("vencimientos", help="Radar de contratos que vencen.")
    p_v.add_argument("--sector", help="División CPV de 2 dígitos (p. ej. 45).")

    p_b = sub.add_parser("baja", help="Estadísticas de baja temeraria por CPV.")
    p_b.add_argument("--cpv", required=True)

    p_r = sub.add_parser("ranking", help="Ranking de adjudicatarios de un sector.")
    p_r.add_argument("sector")

    p_m = sub.add_parser("matches", help="Tus coincidencias (requiere API key).")
    p_m.add_argument("--limit", type=int, default=20)

    args = parser.parse_args(argv)
    lp = LicitaPilot(api_key=args.api_key)

    try:
        if args.cmd == "tenders":
            page = lp.tenders(cpv=args.cpv, province=args.province, state=args.state, limit=args.limit)
            if args.json:
                print(json.dumps([t.raw for t in page], ensure_ascii=False, indent=2))
            else:
                _print_tenders(page)
        elif args.cmd == "vencimientos":
            data = lp.vencimientos(sector=args.sector)
            if args.json:
                print(json.dumps(data, ensure_ascii=False, indent=2))
            else:
                print(f"Total próximos vencimientos: {data.get('total', '—')} "
                      f"(90 días: {data.get('next_90', '—')})")
                for s in data.get("sectors", [])[:15]:
                    print(f"  · {s.get('name')} (CPV {s.get('code')}): {s.get('total')}")
        elif args.cmd == "baja":
            data = lp.baja_temeraria(args.cpv)
            print(json.dumps(data, ensure_ascii=False, indent=2))
        elif args.cmd == "ranking":
            data = lp.ranking_adjudicatarios(args.sector)
            print(json.dumps(data, ensure_ascii=False, indent=2))
        elif args.cmd == "matches":
            page = lp.matches(limit=args.limit)
            if args.json:
                print(json.dumps([m.raw for m in page], ensure_ascii=False, indent=2))
            else:
                for m in page:
                    print(f"[{m.relevance_score}] {m.tender.title} — {m.status}")
                print(f"\n{len(page)} de {page.total} coincidencia(s).")
    except LicitaPilotError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    finally:
        lp.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
