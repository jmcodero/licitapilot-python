"""Tests del cliente con respuestas HTTP simuladas (respx). No tocan la red real."""
import httpx
import pytest
import respx

from licitapilot import APIError, AuthRequiredError, LicitaPilot

BASE = "https://licitapilot.com/api"

TENDER = {
    "id": 1, "title": "Obras de urbanización", "status": "PUBLISHED",
    "contracting_authority": "Ayto. Madrid", "province": "Madrid",
    "cpv_codes": ["45000000"], "budget_amount": 1200000.0,
    "publication_date": "2026-07-01T00:00:00", "deadline_date": "2026-08-01T00:00:00",
    "url": "https://licitapilot.com/licitacion/1",
}


@respx.mock
def test_tenders_uses_v1_with_key():
    route = respx.get(f"{BASE}/v1/tenders").mock(
        return_value=httpx.Response(200, json={"total": 1, "limit": 20, "offset": 0, "items": [TENDER]})
    )
    lp = LicitaPilot(api_key="lp_live_test")
    page = lp.tenders(cpv="45")
    assert page.total == 1
    t = page.items[0]
    assert t.cpv == "45000000"
    assert t.budget_amount == 1200000.0
    assert t.publication_date.year == 2026
    assert route.calls.last.request.headers["Authorization"] == "Bearer lp_live_test"


def test_tenders_without_key_raises():
    lp = LicitaPilot()
    with pytest.raises(AuthRequiredError):
        lp.tenders()


def test_matches_without_key_raises():
    lp = LicitaPilot()
    with pytest.raises(AuthRequiredError):
        lp.matches()


@respx.mock
def test_public_vencimientos_no_key():
    respx.get(f"{BASE}/public/vencimientos/45").mock(
        return_value=httpx.Response(200, json={"code": "45", "sector": "Construcción", "total": 7, "items": []})
    )
    data = LicitaPilot().vencimientos(sector="45")
    assert data["total"] == 7
    assert data["sector"] == "Construcción"


@respx.mock
def test_api_error_propagates():
    respx.get(f"{BASE}/public/estadisticas/baja-temeraria/45").mock(
        return_value=httpx.Response(429, json={"detail": "rate limited"})
    )
    lp = LicitaPilot()
    with pytest.raises(APIError) as ei:
        lp.baja_temeraria("45")
    assert ei.value.status_code == 429


@respx.mock
def test_iter_tenders_paginates():
    page1 = {"total": 3, "limit": 2, "offset": 0, "items": [TENDER, {**TENDER, "id": 2}]}
    page2 = {"total": 3, "limit": 2, "offset": 2, "items": [{**TENDER, "id": 3}]}
    respx.get(f"{BASE}/v1/tenders").mock(
        side_effect=[httpx.Response(200, json=page1), httpx.Response(200, json=page2)]
    )
    lp = LicitaPilot(api_key="lp_live_test")
    ids = [t.id for t in lp.iter_tenders(page_size=2)]
    assert ids == [1, 2, 3]
