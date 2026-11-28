import streamlit as st
import plotly.express as px
from data.connection import ConexionError
from business import auditoria_service as service

st.set_page_config(page_title="Auditoría", layout="wide")
st.title("Módulo 5: Auditoría")

try:
    tab_usuarios, tab_roles, tab_privilegios, tab_objetos = st.tabs(
        ["Usuarios", "Roles", "Privilegios", "Objetos inválidos"]
    )

    # --- Pestaña: Usuarios ---
    with tab_usuarios:
        st.subheader("Usuarios registrados en la instancia")
        incluir_sistema = st.toggle(
            "Mostrar usuarios del sistema (mantenidos por Oracle)", value=False
        )
        resumen_usuarios = service.obtener_resumen_usuarios(incluir_sistema)

        c1, c2, c3 = st.columns(3)
        c1.metric("Total de usuarios", resumen_usuarios["total"])
        c2.metric("Cuentas abiertas", resumen_usuarios["abiertos"])
        c3.metric("Bloqueadas/expiradas", resumen_usuarios["bloqueados_o_expirados"])

        df_usuarios = resumen_usuarios["detalle"]
        if df_usuarios.empty:
            st.info("No se encontraron usuarios con los filtros actuales.")
        else:
            conteo_estado = df_usuarios["ESTADO_CUENTA"].value_counts().reset_index()
            conteo_estado.columns = ["ESTADO_CUENTA", "CANTIDAD"]
            fig_usuarios = px.bar(
                conteo_estado,
                x="ESTADO_CUENTA",
                y="CANTIDAD",
                title="Usuarios por estado de cuenta",
                labels={"ESTADO_CUENTA": "Estado", "CANTIDAD": "Cantidad"},
            )
            st.plotly_chart(fig_usuarios, use_container_width=True)
            st.dataframe(df_usuarios, use_container_width=True)

            if resumen_usuarios["bloqueados_o_expirados"] > 0:
                st.warning(
                    f"Hay {resumen_usuarios['bloqueados_o_expirados']} cuenta(s) bloqueada(s) "
                    "o expirada(s). Revisar si corresponde reactivarlas o si es una condición esperada."
                )
            else:
                st.success("Todas las cuentas visibles están en estado OPEN.")

    # --- Pestaña: Roles ---
    with tab_roles:
        st.subheader("Roles otorgados por usuario")
        lista_usuarios = service.obtener_lista_usuarios()

        if not lista_usuarios:
            st.info("No se encontraron usuarios para consultar sus roles.")
        else:
            usuario_seleccionado = st.selectbox("Usuario", lista_usuarios, key="usuario_roles")
            info_roles = service.obtener_roles_de_usuario(usuario_seleccionado)

            c1, c2 = st.columns(2)
            c1.metric("Roles otorgados", info_roles["total_roles"])
            c2.metric("Con ADMIN OPTION", info_roles["con_admin_option"])

            df_roles = info_roles["detalle"]
            if df_roles.empty:
                st.info(f"El usuario {usuario_seleccionado} no tiene roles otorgados directamente.")
            else:
                fig_roles = px.bar(
                    df_roles,
                    x="ROL_OTORGADO",
                    y=[1] * len(df_roles),
                    color="CON_ADMIN_OPTION",
                    title=f"Roles otorgados a {usuario_seleccionado}",
                    labels={"ROL_OTORGADO": "Rol", "y": "Otorgado"},
                )
                fig_roles.update_layout(yaxis_title="", yaxis_showticklabels=False)
                st.plotly_chart(fig_roles, use_container_width=True)
                st.dataframe(df_roles, use_container_width=True)

                if info_roles["con_admin_option"] > 0:
                    st.warning(
                        f"{usuario_seleccionado} puede otorgar {info_roles['con_admin_option']} "
                        "de sus roles a otros usuarios (ADMIN OPTION). Verificar que sea necesario."
                    )
                else:
                    st.success(f"{usuario_seleccionado} no tiene roles con ADMIN OPTION.")

            with st.expander("Ver todos los roles disponibles en la instancia"):
                st.dataframe(service.obtener_roles_disponibles(), use_container_width=True)

    # --- Pestaña: Privilegios ---
    with tab_privilegios:
        st.subheader("Privilegios por usuario o rol")
        lista_otorgados = service.obtener_otorgados_disponibles()

        if not lista_otorgados:
            st.info("No se encontraron usuarios ni roles para consultar privilegios.")
        else:
            grantee_seleccionado = st.selectbox("Usuario o rol", lista_otorgados, key="grantee_privilegios")
            privilegios = service.obtener_privilegios(grantee_seleccionado)

            st.metric("Privilegios sensibles detectados", privilegios["total_sensibles"])

            st.caption("Privilegios de sistema (DBA_SYS_PRIVS)")
            df_sistema = privilegios["sistema"]
            if df_sistema.empty:
                st.info(f"{grantee_seleccionado} no tiene privilegios de sistema directos.")
            else:
                st.dataframe(
                    df_sistema.style.apply(
                        lambda _: [
                            "background-color: #ffd6d6" if sensible else ""
                            for sensible in df_sistema["ES_SENSIBLE"]
                        ],
                        axis=0,
                    ),
                    use_container_width=True,
                )

            st.caption("Privilegios sobre objetos (DBA_TAB_PRIVS)")
            df_objetos = privilegios["objetos"]
            if df_objetos.empty:
                st.info(f"{grantee_seleccionado} no tiene privilegios directos sobre objetos.")
            else:
                st.dataframe(
                    df_objetos.style.apply(
                        lambda _: [
                            "background-color: #ffd6d6" if sensible else ""
                            for sensible in df_objetos["ES_SENSIBLE"]
                        ],
                        axis=0,
                    ),
                    use_container_width=True,
                )

            if not df_sistema.empty or not df_objetos.empty:
                resumen_sensibilidad = px.bar(
                    x=["Sensibles", "No sensibles"],
                    y=[
                        privilegios["total_sensibles"],
                        len(df_sistema) + len(df_objetos) - privilegios["total_sensibles"],
                    ],
                    color=["Sensibles", "No sensibles"],
                    color_discrete_map={"Sensibles": "#d62728", "No sensibles": "#2ca02c"},
                    title=f"Privilegios de {grantee_seleccionado} por nivel de riesgo",
                    labels={"x": "Categoría", "y": "Cantidad"},
                )
                st.plotly_chart(resumen_sensibilidad, use_container_width=True)

            if privilegios["total_sensibles"] > 0:
                st.warning(
                    f"{grantee_seleccionado} tiene {privilegios['total_sensibles']} privilegio(s) "
                    "sensible(s) (ANY, DBA o ALTER SYSTEM). Confirmar que sean estrictamente necesarios."
                )
            else:
                st.success(f"{grantee_seleccionado} no tiene privilegios sensibles directos.")

    # --- Pestaña: Objetos inválidos ---
    with tab_objetos:
        st.subheader("Objetos inválidos o con errores de compilación")
        df_invalidos = service.obtener_objetos_invalidos()

        if df_invalidos.empty:
            st.success("No hay objetos inválidos.")
        else:
            st.metric("Objetos inválidos", len(df_invalidos))

            conteo_tipo = df_invalidos["TIPO_OBJETO"].value_counts().reset_index()
            conteo_tipo.columns = ["TIPO_OBJETO", "CANTIDAD"]
            fig_invalidos = px.bar(
                conteo_tipo,
                x="TIPO_OBJETO",
                y="CANTIDAD",
                title="Objetos inválidos por tipo",
                labels={"TIPO_OBJETO": "Tipo de objeto", "CANTIDAD": "Cantidad"},
            )
            st.plotly_chart(fig_invalidos, use_container_width=True)
            st.dataframe(df_invalidos, use_container_width=True)
            st.warning(
                f"Hay {len(df_invalidos)} objeto(s) inválido(s). Pueden recompilarse desde el "
                "Módulo 6 (Mantenimiento Preventivo) una vez implementado, o manualmente con "
                "ALTER ... COMPILE."
            )

            df_invalidos["ETIQUETA"] = df_invalidos["ESQUEMA"] + "." + df_invalidos["NOMBRE_OBJETO"]
            objeto_seleccionado = st.selectbox(
                "Ver errores de compilación del objeto", df_invalidos["ETIQUETA"].tolist()
            )
            esquema_sel, nombre_sel = objeto_seleccionado.split(".", 1)
            df_errores = service.obtener_errores_objeto(esquema_sel, nombre_sel)

            if df_errores.empty:
                st.info("No se encontraron detalles de error en DBA_ERRORS para este objeto.")
            else:
                st.dataframe(df_errores, use_container_width=True)

except ConexionError as e:
    mensaje = str(e)
    if "ORA-00942" in mensaje:
        st.error("Faltan permisos sobre las vistas de auditoría (DBA_USERS, DBA_ROLES, DBA_SYS_PRIVS, etc.).")
        st.info(
            "Ejecute database/scripts/03_permisos_modulo5.sql conectado como SYS AS SYSDBA "
            "y vuelva a intentar."
        )
    else:
        st.error(f"No se pudo obtener la información de auditoría: {e}")
        st.info("Verifique que la base de datos esté disponible y que las credenciales sean correctas.")
