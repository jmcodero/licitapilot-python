"""Exporta a CSV las licitaciones abiertas de un sector (CPV) — sin clave.

    python examples/export_csv.py 45 obras_madrid.csv

Recorre todas las páginas con iter_tenders() y vuelca las columnas clave.
"""
import csv
import sys

from licitapilot import LicitaPilot

cpv = sys.argv[1] if len(sys.argv) > 1 else "45"
out = sys.argv[2] if len(sys.argv) > 2 else f"licitaciones_cpv_{cpv}.csv"

lp = LicitaPilot()  # capa pública, sin registro
cols = ["id", "title", "contracting_authority", "province", "budget_amount",
        "deadline_date", "cpv", "url"]

with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(cols)
    n = 0
    for t in lp.iter_tenders(cpv=cpv, state="open", max_items=500):
        w.writerow([t.id, t.title, t.contracting_authority, t.province,
                    t.budget_amount, t.deadline_date, t.cpv, t.url])
        n += 1

print(f"Exportadas {n} licitaciones a {out}")
