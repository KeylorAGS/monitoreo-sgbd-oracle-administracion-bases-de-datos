from data.repository import auditoria_repository as repo

# Palabras que marcan un privilegio como sensible.
PALABRAS_PRIVILEGIO_SENSIBLE = ("ANY", "DBA", "ALTER SYSTEM")


def _es_privilegio_sensible(privilegio: str) -> bool:
    privilegio_mayus = (privilegio or "").upper()
    return any(palabra in privilegio_mayus for palabra in PALABRAS_PRIVILEGIO_SENSIBLE)


def obtener_resumen_usuarios(incluir_sistema: bool = False) -> dict:
    """Usuarios registrados, con total, abiertos y bloqueados/expirados."""
    df = repo.obtener_usuarios()
    if not incluir_sistema and not df.empty:
        df = df[df["MANTENIDO_POR_ORACLE"] != "Y"]

    total = len(df)
    abiertos = int((df["ESTADO_CUENTA"] == "OPEN").sum()) if total else 0
    bloqueados_o_expirados = total - abiertos

    return {
        "detalle": df,
        "total": total,
        "abiertos": abiertos,
        "bloqueados_o_expirados": bloqueados_o_expirados,
    }


def obtener_lista_usuarios() -> list:
    df = repo.obtener_nombres_usuario()
    return df["USUARIO"].tolist() if not df.empty else []


def obtener_roles_disponibles():
    return repo.obtener_roles_disponibles()


def obtener_roles_de_usuario(usuario: str) -> dict:
    """Roles otorgados a un usuario y cuántos tienen ADMIN OPTION."""
    df = repo.obtener_roles_de_usuario(usuario)
    con_admin_option = int((df["CON_ADMIN_OPTION"] == "YES").sum()) if not df.empty else 0
    return {
        "detalle": df,
        "total_roles": len(df),
        "con_admin_option": con_admin_option,
    }


def obtener_otorgados_disponibles() -> list:
    """Usuarios y roles combinados, para el selector de privilegios."""
    df = repo.obtener_otorgados_disponibles()
    return df["NOMBRE"].tolist() if not df.empty else []


def obtener_privilegios(grantee: str) -> dict:
    """Privilegios de sistema y de objetos otorgados a un usuario o rol."""
    df_sistema = repo.obtener_privilegios_sistema(grantee)
    df_objetos = repo.obtener_privilegios_objetos(grantee)

    if not df_sistema.empty:
        df_sistema["ES_SENSIBLE"] = df_sistema["PRIVILEGIO"].apply(_es_privilegio_sensible)
    if not df_objetos.empty:
        df_objetos["ES_SENSIBLE"] = df_objetos["PRIVILEGIO"].apply(_es_privilegio_sensible)

    total_sensibles = (
        int(df_sistema["ES_SENSIBLE"].sum()) if not df_sistema.empty else 0
    ) + (
        int(df_objetos["ES_SENSIBLE"].sum()) if not df_objetos.empty else 0
    )

    return {
        "sistema": df_sistema,
        "objetos": df_objetos,
        "total_sensibles": total_sensibles,
    }


def obtener_objetos_invalidos():
    """Objetos inválidos, excluyendo los esquemas de Oracle."""
    return repo.obtener_objetos_invalidos()


def obtener_errores_objeto(esquema: str, nombre_objeto: str):
    return repo.obtener_errores_objeto(esquema, nombre_objeto)
