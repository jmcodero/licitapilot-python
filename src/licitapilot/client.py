"""Cliente síncrono de la API de LicitaPilot.

Diseño en dos capas:

* **Capa gratis (sin clave):** los mismos datos abiertos que ya publica
  licitapilot.com — radar de vencimientos, baja temeraria, rankings de
  adjudicatarios y ficha pública de licitación. Funciona sin registrarse.
* **Capa con clave (con ``api_key``):** ``/v1`` autenticada — listado masivo de
  licitaciones (histórico + filtros) y tus *matches* personalizados por perfil.

El listado masivo (``tenders()``) y los *matches* necesitan el plan Profesional o superior: sin clave
lanzan ``AuthRequiredError``. La capa gratis no compite con ellos.
"""
from __future__ import annotations

from typing import Iterator, Optional

import httpx

from .exceptions import APIError, AuthRequiredError
from .models import Match, Page, Tender

__all__ = ["LicitaPilot"]

DEFAULT_BASE_URL = "https://licitapilot.com/api"
USER_AGENT = "licitapilot-python/0.1.0 (+https://github.com/jmcodero/licitapilot-python)"


class LicitaPilot:
    """Punto de entrada del SDK.

    Args:
        api_key: clave ``lp_live_…``, incluida desde el plan Profesional. Opcional: sin ella tienes
            acceso a toda la capa pública.
        base_url: raíz de la API (útil para apuntar a un entorno propio).
        timeout: timeout de red en segundos.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 30.0,
    ):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        self._http = httpx.Client(timeout=timeout, headers=headers)

    # ── infra ────────────────────────────────────────────────────────────────
    def _get(self, path: str, params: Optional[dict] = None) -> dict:
        url = f"{self.base_url}{path}"
        clean = {k: v for k, v in (params or {}).items() if v is not None}
        try:
            resp = self._http.get(url, params=clean)
        except httpx.HTTPError as exc:  # red caída, DNS, timeout…
            raise APIError(0, f"Fallo de red: {exc}") from exc
        if resp.status_code >= 400:
            try:
                payload = resp.json()
                detail = payload.get("detail") or payload
            except Exception:
                payload, detail = {}, resp.text[:200]
            raise APIError(resp.status_code, str(detail), payload)
        return resp.json()

    def _require_key(self) -> None:
        if not self.api_key:
            raise AuthRequiredError()

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> "LicitaPilot":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    # ── licitaciones ─────────────────────────────────────────────────────────
    def tenders(
        self,
        *,
        cpv: Optional[str] = None,
        province: Optional[str] = None,
        state: str = "open",
        limit: int = 20,
        offset: int = 0,
    ) -> Page:
        """Lista licitaciones (``/v1``). Requiere API key (desde el plan Profesional).

        Args:
            cpv: prefijo CPV (p. ej. ``"45"`` para construcción).
            province: nombre de provincia (coincidencia parcial).
            state: ``"open"``, ``"awarded"`` o ``"all"``.
        """
        self._require_key()
        params = {"cpv": cpv, "province": province, "state": state, "limit": limit, "offset": offset}
        data = self._get("/v1/tenders", params)
        items = [Tender.from_dict(x) for x in data.get("items", [])]
        return Page(items=items, total=data.get("total", len(items)),
                    limit=data.get("limit", limit), offset=data.get("offset", offset))

    def iter_tenders(self, *, page_size: int = 50, max_items: Optional[int] = None, **filters) -> Iterator[Tender]:
        """Itera todas las licitaciones paginando de forma transparente (desde el plan Profesional)."""
        offset, yielded = 0, 0
        while True:
            page = self.tenders(limit=page_size, offset=offset, **filters)
            if not page.items:
                return
            for t in page.items:
                yield t
                yielded += 1
                if max_items and yielded >= max_items:
                    return
            offset += page_size
            if offset >= page.total:
                return

    def tender(self, tender_id: int) -> Tender:
        """Ficha pública de una licitación por su id."""
        data = self._get(f"/public/licitacion/{tender_id}")
        return Tender.from_dict(data)

    # ── estadísticas públicas ("el foso") ────────────────────────────────────
    def baja_temeraria(self, cpv: str) -> dict:
        """Estadísticas de baja temeraria para una división/código CPV.

        Args:
            cpv: código CPV (p. ej. ``"45"`` o ``"45000000"``).
        """
        return self._get(f"/public/estadisticas/baja-temeraria/{cpv}")

    def vencimientos(self, sector: Optional[str] = None) -> dict:
        """Radar de vencimientos: contratos que caducan y volverán a licitarse.

        Sin ``sector`` devuelve el hub global; con un sector (división CPV de 2
        dígitos) devuelve el detalle de ese sector.
        """
        return self._get(f"/public/vencimientos/{sector}" if sector else "/public/vencimientos")

    def ranking_adjudicatarios(self, sector: str) -> dict:
        """Ranking público de adjudicatarios de un sector."""
        return self._get(f"/public/empresas/ranking/{sector}")

    def empresa(self, slug: str) -> dict:
        """Ficha pública de una empresa adjudicataria por su slug."""
        return self._get(f"/public/empresa/{slug}")

    # ── Con clave (desde Profesional) ─────────────────────────────────────────
    def matches(self, *, limit: int = 50, offset: int = 0) -> Page:
        """Tus coincidencias personalizadas (requiere API key, desde el plan Profesional)."""
        self._require_key()
        data = self._get("/v1/matches", {"limit": limit, "offset": offset})
        items = [Match.from_dict(x) for x in data.get("items", [])]
        return Page(items=items, total=data.get("total", len(items)),
                    limit=data.get("limit", limit), offset=data.get("offset", offset))
