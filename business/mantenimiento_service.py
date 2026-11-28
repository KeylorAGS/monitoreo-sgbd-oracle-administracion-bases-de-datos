from data.repository import mantenimiento_repository as repo


def _normalizar_esquema(esquema: str | None) -> str:
    """Quita espacios y pasa a mayúsculas (así se guardan los usuarios en Oracle)."""
    return (esquema or "").strip().upper()


def obtener_objetos_invalidos():
    """Objetos inválidos de toda la base (detección)."""
    return repo.obtener_objetos_invalidos(None)


def ejecutar_recalculo_estadisticas(esquema: str) -> dict:
    """
    Recalcula las estadísticas de un esquema y confirma el resultado con
    la fecha del último análisis registrada en DBA_TABLES.
    """
    owner = _normalizar_esquema(esquema)
    if not owner:
        return {"exito": False, "mensaje": "Ingrese el nombre de un esquema."}

    if not repo.existe_esquema(owner):
        return {"exito": False, "mensaje": f"El esquema '{owner}' no existe en esta base de datos."}

    try:
        repo.recalcular_estadisticas_esquema(owner)
    except repo.OperacionMantenimientoError as e:
        return {
            "exito": False,
            "mensaje": f"No se pudieron recalcular las estadísticas de '{owner}': {e}",
        }

    return {
        "exito": True,
        "mensaje": f"Estadísticas recalculadas correctamente para el esquema '{owner}'.",
        "resumen": repo.obtener_resumen_estadisticas(owner),
    }


def ejecutar_recompilacion(esquema: str | None = None) -> dict:
    """
    Recompila los objetos inválidos (de un esquema o de toda la base) y
    resume el resultado: cuántos quedaron válidos, cuántos siguen
    inválidos y cuántos fallaron.
    """
    owner = _normalizar_esquema(esquema) or None

    if owner and not repo.existe_esquema(owner):
        return {"exito": False, "mensaje": f"El esquema '{owner}' no existe en esta base de datos."}

    resultado = repo.recompilar_objetos_invalidos(owner)
    alcance = f"el esquema '{owner}'" if owner else "la base de datos"

    if resultado["total_intentados"] == 0:
        resultado["exito"] = True
        resultado["mensaje"] = f"No hay objetos inválidos en {alcance}: no se requiere recompilar."
        return resultado

    pendientes = resultado["siguen_invalidos"] + resultado["con_error"] + resultado["no_soportados"]
    resultado["exito"] = pendientes == 0
    resultado["mensaje"] = (
        f"Se intentó recompilar {resultado['total_intentados']} objeto(s) en {alcance}: "
        f"{resultado['recompilados']} recompilado(s), "
        f"{resultado['siguen_invalidos']} siguen inválidos, "
        f"{resultado['con_error']} con error y "
        f"{resultado['no_soportados']} no soportado(s)."
    )
    return resultado
