"""LicitaPilot — cliente oficial de la API de licitaciones públicas de España.

    from licitapilot import LicitaPilot

    lp = LicitaPilot()                       # sin clave: capa pública
    print(lp.vencimientos(sector="45"))      # radar de contratos que van a re-licitarse

    lp = LicitaPilot(api_key="lp_live_…")    # desde Profesional: /v1 + matches
    for t in lp.tenders(cpv="45", limit=5):
        print(t.title, t.budget_amount)

Docs y alta: https://licitapilot.com
"""
from .client import LicitaPilot
from .exceptions import APIError, AuthRequiredError, LicitaPilotError
from .models import Match, Page, Tender

__version__ = "0.1.0"
__all__ = [
    "LicitaPilot",
    "Tender",
    "Match",
    "Page",
    "LicitaPilotError",
    "APIError",
    "AuthRequiredError",
    "__version__",
]
