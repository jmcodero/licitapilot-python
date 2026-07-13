"""Envía a Telegram los contratos de tu sector que vencen pronto — sin clave.

Ideal para un cron diario: anticípate a la próxima convocatoria antes que la
competencia. El radar de vencimientos es público.

    export TELEGRAM_BOT_TOKEN=123:abc
    export TELEGRAM_CHAT_ID=987654
    python examples/vencimientos_telegram.py 45   # sector CPV (construcción)
"""
import os
import sys

import httpx

from licitapilot import LicitaPilot

sector = sys.argv[1] if len(sys.argv) > 1 else "45"
token = os.environ["TELEGRAM_BOT_TOKEN"]
chat_id = os.environ["TELEGRAM_CHAT_ID"]

lp = LicitaPilot()
data = lp.vencimientos(sector=sector)

items = data.get("items", [])[:10]
if not items:
    print("Sin vencimientos próximos para este sector.")
    sys.exit(0)

lines = [f"📡 *Vencimientos {data.get('sector', sector)}* — {data.get('total')} en el radar\n"]
for v in items:
    title = v.get("title") or v.get("contracting_authority") or "Contrato"
    when = v.get("contract_end_date") or v.get("estimated_reissue") or ""
    lines.append(f"• {title} — vence {when}")
text = "\n".join(lines)

httpx.post(
    f"https://api.telegram.org/bot{token}/sendMessage",
    json={"chat_id": chat_id, "text": text, "parse_mode": "Markdown"},
    timeout=30,
).raise_for_status()
print("Enviado a Telegram.")
