# licitapilot-python

Cliente oficial de Python para la API de **[LicitaPilot](https://licitapilot.com)** — licitaciones públicas de España (PLACSP y boletines autonómicos), estadísticas de **baja temeraria**, **radar de vencimientos** y **rankings de adjudicatarios**.

[![PyPI](https://img.shields.io/pypi/v/licitapilot.svg)](https://pypi.org/project/licitapilot/)
[![Python](https://img.shields.io/pypi/pyversions/licitapilot.svg)](https://pypi.org/project/licitapilot/)
[![CI](https://github.com/jmcodero/licitapilot-python/actions/workflows/ci.yml/badge.svg)](https://github.com/jmcodero/licitapilot-python/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

> Datos de contratación pública española, listos para tu código en 10 segundos. **La capa pública no necesita registro ni clave.**

```python
from licitapilot import LicitaPilot

lp = LicitaPilot()                              # sin clave
for t in lp.tenders(cpv="45", state="open", limit=5):
    print(f"{t.title} — {t.budget_amount} €  ({t.province})")
```

---

## Instalación

```bash
pip install licitapilot
```

## Dos capas

| Capa | Necesita clave | Qué te da |
|------|:---:|-----------|
| **Pública** | ❌ | Listado de licitaciones, baja temeraria, radar de vencimientos, rankings de adjudicatarios, ficha de empresa |
| **Empresa** | ✅ `lp_live_…` | `/v1` completa: filtros avanzados y tus *matches* personalizados por perfil |

Consigue tu clave en **[licitapilot.com](https://licitapilot.com)** (plan Empresa).

## Uso

### Licitaciones (público)

```python
lp = LicitaPilot()

# Una página
page = lp.tenders(cpv="72", province="Madrid", state="open", limit=20)
print(page.total, "resultados")

# Paginación automática (generador)
for t in lp.iter_tenders(cpv="45", state="open", max_items=500):
    print(t.id, t.title, t.url)

# Ficha por id
t = lp.tender(123)
```

### "El foso": baja temeraria y vencimientos (público)

```python
lp.baja_temeraria("45")            # cuánto se baja de media en construcción
lp.vencimientos()                  # hub global de contratos que caducan
lp.vencimientos(sector="45")       # detalle de un sector (división CPV)
lp.ranking_adjudicatarios("obras") # quién gana más en un sector
lp.empresa("acme-construcciones")  # ficha pública de una adjudicataria
```

### Matches personalizados (plan Empresa)

```python
lp = LicitaPilot(api_key="lp_live_…")   # o export LICITAPILOT_API_KEY=…
for m in lp.matches(limit=50):
    print(m.relevance_score, m.tender.title, m.status)
```

## CLI

Instalar el paquete te da el comando `licitapilot`:

```bash
licitapilot tenders --cpv 45 --province Madrid
licitapilot vencimientos --sector 45
licitapilot baja --cpv 45
licitapilot ranking obras
licitapilot matches            # usa LICITAPILOT_API_KEY

licitapilot tenders --cpv 72 --json   # salida JSON para pipes
```

## Ejemplos

Recetas listas para copiar en [`examples/`](examples/):

- [`export_csv.py`](examples/export_csv.py) — vuelca a CSV todas las licitaciones abiertas de un CPV.
- [`vencimientos_telegram.py`](examples/vencimientos_telegram.py) — bot de Telegram que te avisa de contratos que van a re-licitarse.
- [`streamlit_foso.py`](examples/streamlit_foso.py) — dashboard de baja temeraria por sector.

## Manejo de errores

```python
from licitapilot import LicitaPilot, APIError, AuthRequiredError

try:
    LicitaPilot().matches()          # sin clave
except AuthRequiredError:
    ...                              # esta operación es de plan Empresa
except APIError as e:
    print(e.status_code, e.payload)  # la API devolvió 4xx/5xx
```

## Desarrollo

```bash
pip install -e ".[dev]"
ruff check src tests
pytest -q            # tests con HTTP simulado, sin red
```

## Sobre LicitaPilot

[LicitaPilot](https://licitapilot.com) es el copiloto de licitaciones públicas para empresas y autónomos en España: alertas por perfil, análisis con IA, radar de vencimientos, grafo de competidores y escritos jurídicos asistidos. Este SDK expone parte de esos datos de forma programática.

## Licencia

MIT © LicitaPilot
