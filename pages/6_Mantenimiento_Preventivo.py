import streamlit as st
from data.connection import ConexionError
from business import mantenimiento_service as service

st.set_page_config(page_title="Mantenimiento Preventivo", layout="wide")
st.title("Módulo 6: Mantenimiento Preventivo")
st.write("Detección de objetos inválidos, recálculo de estadísticas y recompilación.")

try:
    tab_invalidos, tab_estadisticas, tab_recompilar = st.tabs(
        ["Objetos inválidos", "Recálculo de estadísticas", "Recompilación"]
    )

    # --- Pestaña: detección de objetos inválidos ---
    with tab_invalidos:
        st.subheader("Detección de objetos inválidos (DBA_OBJECTS)")
        if st.button("Cargar / actualizar lista de objetos inválidos"):
            df = service.obtener_objetos_invalidos()
            if df.empty:
                st.success("No se encontraron objetos con estado INVALID en la base de datos.")
            else:
                st.warning(f"Se encontraron {len(df)} objeto(s) inválido(s).")
                st.dataframe(df, use_container_width=True)

    # --- Pestaña: recálculo de estadísticas ---
    with tab_estadisticas:
        st.subheader("Recálculo de estadísticas (DBMS_STATS)")
        st.info(
            "Actualizar las estadísticas permite al optimizador de Oracle generar "
            "planes de ejecución eficientes."
        )
        esquema_stats = st.text_input(
            "Esquema / usuario:", placeholder="Ej. APP_DBMONITOR", key="esquema_stats"
        )
        if st.button("Recalcular estadísticas"):
            resultado = service.ejecutar_recalculo_estadisticas(esquema_stats)
            if resultado["exito"]:
                st.success(resultado["mensaje"])
                st.caption("Confirmación desde DBA_TABLES (fecha del último análisis):")
                st.dataframe(resultado["resumen"], use_container_width=True)
            else:
                st.error(resultado["mensaje"])

    # --- Pestaña: recompilación ---
    with tab_recompilar:
        st.subheader("Recompilación de objetos inválidos")
        st.info(
            "Ejecuta ALTER ... COMPILE sobre cada objeto inválido y verifica en "
            "DBA_OBJECTS cuáles quedaron válidos. Los objetos de otros esquemas "
            "requieren los privilegios ALTER ANY que otorga 04_permisos_modulo6.sql."
        )
        esquema_recomp = st.text_input(
            "Esquema específico (opcional, vacío = toda la base):",
            placeholder="Ej. APP_DBMONITOR",
            key="esquema_recomp",
        )
        if st.button("Ejecutar recompilación"):
            with st.spinner("Recompilando objetos..."):
                resultado = service.ejecutar_recompilacion(esquema_recomp)

            if resultado["exito"]:
                st.success(resultado["mensaje"])
            else:
                st.warning(resultado["mensaje"])

            if resultado.get("truncado"):
                st.info("Había más objetos inválidos que el límite por ejecución (200). "
                        "Vuelva a ejecutar para procesar el resto.")

            detalle = resultado.get("detalle")
            if detalle is not None and not detalle.empty:
                c1, c2, c3 = st.columns(3)
                c1.metric("Recompilados", resultado["recompilados"])
                c2.metric("Siguen inválidos", resultado["siguen_invalidos"])
                c3.metric("Con error", resultado["con_error"])
                st.dataframe(detalle, use_container_width=True)

except ConexionError as e:
    st.error(f"No se pudo completar la operación de mantenimiento: {e}")
    st.info("Verifique que la base de datos esté disponible y que las credenciales sean correctas.")
