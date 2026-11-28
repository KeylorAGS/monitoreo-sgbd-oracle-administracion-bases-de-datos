import streamlit as st
from data.connection import ConexionError
from business import respaldo_service as service

st.set_page_config(page_title="Respaldo y Recuperación", layout="wide")
st.title("Módulo 4: Respaldo y Recuperación")

try:
    # --- Último respaldo exitoso + interpretación administrativa ---
    st.subheader("Último respaldo exitoso")
    resumen = service.obtener_resumen_ultimo_respaldo()

    if not resumen["existe"]:
        st.error(resumen["mensaje"])
        st.info(
            "Esta instancia aún no tiene respaldos registrados en RMAN. "
            "Ejecute un respaldo de prueba (ej. `RMAN> BACKUP DATABASE;`) "
            "para poder demostrar este módulo con datos reales."
        )
    else:
        if resumen["es_riesgo"]:
            st.error(f"⚠️ Riesgo: {resumen['mensaje']}")
        else:
            st.success(f"✅ {resumen['mensaje']}")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Fecha del respaldo", str(resumen["fecha_fin"]))
        c2.metric("Tipo", resumen["tipo"])
        c3.metric("Duración (min)", resumen["duracion_minutos"])
        c4.metric("Tamaño (MB)", resumen["tamano_salida_mb"])

    st.divider()

    # --- Resumen por tipo de respaldo ---
    st.subheader("Tipos de respaldo realizados")
    df_tipos = service.obtener_resumen_por_tipo()
    if df_tipos.empty:
        st.info("No hay información de V$BACKUP_SET disponible todavía.")
    else:
        st.dataframe(df_tipos, use_container_width=True)

    st.divider()

    # --- Historial básico de respaldos ---
    st.subheader("Historial de respaldos")
    limite = st.slider("Cantidad de registros a mostrar", 5, 50, 20, step=5)
    df_historial = service.obtener_historial_respaldos(limite)
    if df_historial.empty:
        st.info("No se encontraron respaldos en el historial (V$RMAN_BACKUP_JOB_DETAILS).")
    else:
        st.dataframe(df_historial, use_container_width=True)

    st.divider()

    # --- Respaldos con errores o advertencias ---
    st.subheader("Respaldos con errores o advertencias")
    df_problemas = service.obtener_respaldos_con_problemas()
    if df_problemas.empty:
        st.success("No se encontraron respaldos fallidos o incompletos.")
    else:
        st.warning(f"Se encontraron {len(df_problemas)} respaldo(s) con estado distinto a COMPLETED.")
        st.dataframe(df_problemas, use_container_width=True)

except ConexionError as e:
    st.error(f"No se pudo obtener la información de respaldo: {e}")
    st.info("Verifique que la base de datos esté disponible y que las credenciales sean correctas.")
