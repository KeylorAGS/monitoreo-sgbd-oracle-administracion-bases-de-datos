import streamlit as st
import plotly.express as px
from data.connection import ConexionError
from business import almacenamiento_service as service

st.set_page_config(page_title="Gestión del Almacenamiento", layout="wide")
st.title("Módulo 3: Gestión del Almacenamiento")

try:
    # --- Tamaño actual de la base de datos ---
    st.subheader("Tamaño actual de la base de datos")
    resumen = service.obtener_resumen_tamano_bd()
    c1, c2, c3 = st.columns(3)
    c1.metric("Tamaño total (MB)", resumen["tamano_total_mb"])
    c2.metric("Archivos de datos (MB)", resumen["tamano_datos_mb"])
    c3.metric("Archivos temporales (MB)", resumen["tamano_temporal_mb"])

    st.divider()

    # --- Tablespaces ---
    st.subheader("Espacio utilizado y disponible por tablespace")
    tablespaces = service.obtener_tablespaces()
    if tablespaces["hay_riesgo"]:
        st.warning("Hay al menos un tablespace por encima del 85% de uso. Revisar crecimiento.")
    df_ts = tablespaces["detalle"]
    if df_ts.empty:
        st.info("No se encontraron tablespaces.")
    else:
        fig = px.bar(
            df_ts,
            x="TABLESPACE",
            y="PORCENTAJE_USADO",
            color="EN_RIESGO",
            color_discrete_map={True: "#d62728", False: "#2ca02c"},
            title="Porcentaje de uso por tablespace",
            labels={"PORCENTAJE_USADO": "% usado", "TABLESPACE": "Tablespace"},
        )
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(df_ts, use_container_width=True)

    st.divider()

    # --- Archivos de datos ---
    st.subheader("Archivos de datos")
    df_archivos = service.obtener_archivos_datos()
    st.dataframe(df_archivos, use_container_width=True)

    st.divider()

    # --- Objetos con mayor consumo de almacenamiento ---
    st.subheader("Objetos con mayor consumo de almacenamiento")
    limite = st.slider("Cantidad de objetos a mostrar", 5, 30, 15, step=5)
    df_objetos = service.obtener_objetos_mayor_tamano(limite)
    if df_objetos.empty:
        st.info("No se encontraron objetos (fuera de SYS/SYSTEM).")
    else:
        fig_obj = px.bar(
            df_objetos.head(10),
            x="TAMANO_MB",
            y="NOMBRE_OBJETO",
            orientation="h",
            title="Top 10 objetos por tamaño (MB)",
        )
        fig_obj.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_obj, use_container_width=True)
        st.dataframe(df_objetos, use_container_width=True)

    st.divider()

    # --- Crecimiento de la base de datos (historial propio) ---
    st.subheader("Crecimiento de la base de datos")
    st.caption(
        "Oracle no conserva historial de tamaño sin el paquete AWR. Esta sección "
        "registra una fotografía real del tamaño cada vez que se presiona el botón."
    )
    if st.button("Registrar fotografía actual y actualizar historial"):
        df_hist = service.registrar_y_obtener_crecimiento()
    else:
        from data.repository import almacenamiento_repository as repo
        df_hist = repo.obtener_historial_crecimiento()

    if df_hist.empty:
        st.info("Aún no hay fotografías registradas. Presione el botón para iniciar el historial.")
    else:
        fig_crec = px.line(
            df_hist,
            x="FECHA_REGISTRO",
            y="TAMANO_TOTAL_MB",
            markers=True,
            title="Evolución del tamaño total de la base de datos (MB)",
        )
        st.plotly_chart(fig_crec, use_container_width=True)
        st.dataframe(df_hist, use_container_width=True)

except ConexionError as e:
    st.error(f"No se pudo obtener la información de almacenamiento: {e}")
    st.info("Verifique que la base de datos esté disponible y que las credenciales sean correctas.")
except ValueError as e:
    st.warning(str(e))
