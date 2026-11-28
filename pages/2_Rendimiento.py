import streamlit as st
import plotly.express as px
from data.connection import ConexionError
from business import rendimiento_service as service

st.set_page_config(page_title="Monitoreo de Rendimiento", layout="wide")
st.title("Módulo 2: Monitoreo de Rendimiento")

limite = st.sidebar.slider(
    "Cantidad de registros a mostrar", min_value=5, max_value=30, value=15, step=5
)

try:
    # --- Consultas con mayor consumo de recursos ---
    st.subheader("Consultas SQL con mayor consumo de recursos (CPU)")
    df_top_sql = service.obtener_consultas_mayor_consumo(limite)

    if df_top_sql.empty:
        st.info("No se encontraron consultas registradas en el área compartida (v$sqlarea).")
    else:
        fig = px.bar(
            df_top_sql.head(10),
            x="CPU_SEGUNDOS",
            y="SQL_ID",
            orientation="h",
            title="Top 10 consultas por tiempo de CPU (segundos)",
            labels={"CPU_SEGUNDOS": "CPU (s)", "SQL_ID": "SQL ID"},
        )
        fig.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(df_top_sql, use_container_width=True)

    st.divider()

    # --- Tiempo promedio de ejecución ---
    st.subheader("Tiempo promedio de ejecución de consultas")
    df_tiempos = service.obtener_tiempos_promedio_ejecucion(limite)

    if df_tiempos.empty:
        st.info("No hay consultas con ejecuciones registradas todavía.")
    else:
        columnas_visibles = [c for c in df_tiempos.columns if c != "ES_LENTA"]
        st.dataframe(
            df_tiempos[columnas_visibles].style.apply(
                lambda _: [
                    "background-color: #ffd6d6" if lenta else ""
                    for lenta in df_tiempos["ES_LENTA"]
                ],
                axis=0,
            ),
            use_container_width=True,
        )
        st.caption(
            f"Resaltadas en rojo: consultas con tiempo promedio mayor a "
            f"{service.UMBRAL_TIEMPO_PROMEDIO_SEGUNDOS} segundo(s)."
        )

    st.divider()

    # --- Sesiones activas y bloqueadas ---
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Sesiones activas")
        df_sesiones = service.obtener_sesiones_activas()
        st.metric("Total de sesiones activas", len(df_sesiones))
        st.dataframe(df_sesiones, use_container_width=True)

    with col2:
        st.subheader("Sesiones bloqueadas")
        bloqueos = service.obtener_sesiones_bloqueadas()
        if bloqueos["hay_bloqueos"]:
            st.error(f"Hay {bloqueos['cantidad']} sesión(es) bloqueada(s) en este momento.")
            st.dataframe(bloqueos["detalle"], use_container_width=True)
        else:
            st.success("No se detectaron sesiones bloqueadas en este momento.")

    st.divider()

    # --- Procesos con mayor consumo de CPU o memoria ---
    st.subheader("Procesos con mayor consumo de CPU o memoria")
    recursos = service.obtener_procesos_top_recursos(limite=10)
    tab_memoria, tab_cpu = st.tabs(["Memoria (PGA)", "CPU"])

    with tab_memoria:
        if recursos["memoria"].empty:
            st.info("No hay datos de memoria de procesos disponibles.")
        else:
            st.dataframe(recursos["memoria"], use_container_width=True)

    with tab_cpu:
        if recursos["cpu"].empty:
            st.info("No hay datos de consumo de CPU por sesión disponibles.")
        else:
            st.dataframe(recursos["cpu"], use_container_width=True)

except ConexionError as e:
    st.error(f"No se pudo obtener la información de rendimiento: {e}")
    st.info("Verifique que la base de datos esté disponible y que las credenciales sean correctas.")