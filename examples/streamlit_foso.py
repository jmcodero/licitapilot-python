"""Dashboard 'el foso': baja temeraria por CPV con Streamlit — sin clave.

    pip install streamlit licitapilot
    streamlit run examples/streamlit_foso.py

Explora cuánto se baja de media en cada sector para calibrar tus ofertas.
"""
import streamlit as st

from licitapilot import LicitaPilot

st.set_page_config(page_title="El foso · LicitaPilot", page_icon="📉", layout="centered")
st.title("📉 Baja temeraria por sector (CPV)")
st.caption("Datos públicos de LicitaPilot · https://licitapilot.com")

lp = LicitaPilot()

cpv = st.text_input("Código o división CPV", value="45", help="p. ej. 45 (construcción), 72 (informática)")

if cpv:
    try:
        data = lp.baja_temeraria(cpv)
    except Exception as exc:  # noqa: BLE001
        st.error(f"No hay datos para el CPV {cpv}: {exc}")
        st.stop()

    cols = st.columns(3)
    cols[0].metric("Licitaciones analizadas", data.get("total", "—"))
    cols[1].metric("Baja media", f"{data.get('avg_drop_pct', '—')}%")
    cols[2].metric("Baja máxima", f"{data.get('max_drop_pct', '—')}%")

    st.subheader("Detalle")
    st.json(data)
