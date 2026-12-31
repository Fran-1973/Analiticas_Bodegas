from datetime import date
import pandas as pd
import streamlit as st
from supabase import create_client

st.set_page_config(page_title="Analíticas Bodegas", page_icon="🍷", layout="centered")

@st.cache_resource
def get_client():
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

supabase = get_client()

st.title("🍷 Analíticas de Bodega")

tab_ver, tab_nueva = st.tabs(["Consultar", "Nueva analítica"])

with tab_ver:
    col1, col2 = st.columns([2, 1])
    with col1:
        filtro_bodega = st.text_input("Filtrar por bodega", placeholder="Ej. Mad")
    with col2:
        limite = st.selectbox("Filas", [25, 50, 100, 300], index=1)

    query = supabase.table("analiticas").select("*").order("id", desc=True).limit(limite)
    if filtro_bodega.strip():
        query = query.ilike("bodega", f"%{filtro_bodega.strip()}%")

    res = query.execute()
    if res.data:
        df = pd.DataFrame(res.data)
        st.caption(f"Mostrando {len(df)} registros")
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No hay registros que coincidan con el filtro.")

with tab_nueva:
    with st.form("form_analitica", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            fecha = st.date_input("Fecha *", value=date.today(),format="DD/MM/YYYY")
        with c2:
            bodega = st.selectbox("Bodega *", ["Mad", "Abg"])
        with c3:
            deposito = st.text_input("Depósito *", placeholder="Ej. 23")

        c4, c5, c6 = st.columns(3)
        with c4:
            lote_id_txt = st.text_input("Lote ID", placeholder="Opcional (entero)")
        with c5:
            variedad = st.text_input("Variedad", placeholder="Ej. Tempranillo")
        with c6:
            volumen_hl = st.number_input("Volumen (hL)", min_value=0.0, step=1.0, format="%.2f")

        c7, c8 = st.columns([2, 1])
        with c7:
            destino = st.text_input("Destino", placeholder="Ej. Coupage / Embotellado")
        with c8:
            centrifugado = st.checkbox("Centrifugado", value=False)

        st.subheader("Parámetros analíticos")
        p1, p2, p3 = st.columns(3)
        with p1:
            ava = st.number_input("AVA", min_value=0.0, step=0.01, format="%.2f")
            gav_foss = st.number_input("GAV Foss", min_value=0.0, step=0.01, format="%.2f")
        with p2:
            ph = st.number_input("pH", min_value=0.0, max_value=14.0, step=0.01, format="%.2f")
            ph_foss = st.number_input("pH Foss", min_value=0.0, max_value=14.0, step=0.01, format="%.2f")
        with p3:
            so2_libre = st.number_input("SO2 libre", min_value=0.0, step=1.0, format="%.2f")
            so2_total = st.number_input("SO2 total", min_value=0.0, step=1.0, format="%.2f")
            ava_foss = st.number_input("AVA Foss", min_value=0.0, step=0.01, format="%.2f")

        tratamientos = st.text_area("Tratamientos", placeholder="Clarificantes, carbón, goma, etc.")
        observaciones = st.text_area("Observaciones", placeholder="Notas de laboratorio...")

        enviar = st.form_submit_button("Guardar analítica", use_container_width=True)

    if enviar:
        if not bodega.strip() or not deposito.strip():
            st.warning("Completa **Bodega** y **Depósito**.")
        else:
            lote_id = None
            if lote_id_txt.strip():
                try:
                    lote_id = int(lote_id_txt.strip())
                except ValueError:
                    st.error("`lote_id` debe ser un número entero.")
                    st.stop()

            payload = {
                "fecha": fecha.isoformat(),
                "bodega": bodega.strip(),
                "deposito": deposito.strip(),
                "lote_id": lote_id,
                "variedad": variedad.strip() or None,
                "volumen_hl": volumen_hl if volumen_hl > 0 else None,
                "destino": destino.strip() or None,
                "centrifugado": bool(centrifugado),
                "ava": ava if ava > 0 else None,
                "ph": ph if ph > 0 else None,
                "so2_libre": so2_libre if so2_libre > 0 else None,
                "so2_total": so2_total if so2_total > 0 else None,
                "gav_foss": gav_foss if gav_foss > 0 else None,
                "ph_foss": ph_foss if ph_foss > 0 else None,
                "ava_foss": ava_foss if ava_foss > 0 else None,
                "tratamientos": tratamientos.strip() or None,
                "observaciones": observaciones.strip() or None,
            }
            payload_limpio = {k: v for k, v in payload.items() if v is not None}
            try:
                supabase.table("analiticas").insert(payload_limpio).execute()
                st.success("Analítica guardada.")
                st.rerun()
            except Exception as e:
                st.error(f"Error al guardar: {e}")
