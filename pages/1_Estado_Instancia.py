import streamlit as st
from data.connection import ConexionError
from business import instancia_service as service
 
st.set_page_config(page_title="Estado de la Instancia", layout="wide")
st.title("Módulo 1: Estado General de la Instancia")
 
es_multitenant = st.sidebar.toggle(
    "¿Arquitectura Multitenant (CDB/PDB)?", value=True,
    help="Actívalo si la instancia de Oracle usa contenedores (19c+ por defecto)."
)
 
try:
    resumen = service.obtener_resumen_instancia()
 
    col1, col2, col3 = st.columns(3)
    col1.metric("Servidor", resumen["servidor"])
    col1.metric("Instancia", resumen["instancia"])
    col2.metric("Estado", resumen["estado"])
    col2.metric("Estado de la BD", resumen["estado_bd"])
    col3.metric("Tiempo activo", resumen["uptime"])
    col3.metric("Inicio", str(resumen["inicio"]))
 
    st.caption(f"Versión: {resumen['version']}")
 
    st.subheader("Memoria de la instancia")
    m1, m2 = st.columns(2)
    m1.metric("SGA total (MB)", resumen["sga_total_mb"])
    m2.metric("PGA asignada (MB)", resumen["pga_asignada_mb"])
    st.dataframe(resumen["detalle_sga"], use_container_width=True)
 
    st.subheader("Bases de datos administradas")
    df_bds = service.obtener_bases_datos_administradas(es_multitenant)
    st.dataframe(df_bds, use_container_width=True)
 
except ConexionError as e:
    st.error(f"No se pudo obtener la información de la instancia {e}")
    st.info("Verifique que la base de datos esté disponible y que las credenciales sean correctas.")
except ValueError as e:
    st.warning(str(e))