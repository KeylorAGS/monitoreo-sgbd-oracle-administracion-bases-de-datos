from data.repository import respaldo_repository as repo

# Si el último respaldo exitoso tiene más horas que esto, se marca como riesgo.
UMBRAL_HORAS_RIESGO = 24

ETIQUETAS_TIPO_RESPALDO = {
    "D": "Completo (Full)",
    "I": "Incremental",
    "L": "Log de archivo",
}


def _etiquetar_tipo(codigo: str) -> str:
    return ETIQUETAS_TIPO_RESPALDO.get(codigo, codigo)


def obtener_resumen_ultimo_respaldo() -> dict:
    """
    Último respaldo exitoso, con una interpretación administrativa:
    indica si la condición es adecuada o representa un riesgo según
    cuántas horas han pasado desde ese respaldo.
    """
    df = repo.obtener_ultimo_respaldo_exitoso()

    if df.empty:
        return {
            "existe": False,
            "mensaje": "No se encontró ningún respaldo exitoso registrado en RMAN.",
            "es_riesgo": True,
        }

    fila = df.iloc[0]
    fecha_fin = fila["FECHA_FIN"]

    from datetime import datetime
    horas_transcurridas = (datetime.now() - fecha_fin.to_pydatetime()).total_seconds() / 3600
    es_riesgo = horas_transcurridas > UMBRAL_HORAS_RIESGO

    return {
        "existe": True,
        "fecha_inicio": fila["FECHA_INICIO"],
        "fecha_fin": fecha_fin,
        "tipo": _etiquetar_tipo(fila["TIPO_ENTRADA"]),
        "estado": fila["ESTADO"],
        "duracion_minutos": fila["DURACION_MINUTOS"],
        "tamano_salida_mb": fila["TAMANO_SALIDA_MB"],
        "horas_transcurridas": round(horas_transcurridas, 1),
        "es_riesgo": es_riesgo,
        "mensaje": (
            f"Han pasado {round(horas_transcurridas, 1)} horas desde el último respaldo "
            f"exitoso, por encima del umbral de {UMBRAL_HORAS_RIESGO} horas."
            if es_riesgo
            else "El último respaldo exitoso está dentro del umbral esperado."
        ),
    }


def obtener_historial_respaldos(limite: int = 20):
    df = repo.obtener_historial_respaldos(limite)
    if not df.empty:
        df["TIPO_ENTRADA"] = df["TIPO_ENTRADA"].apply(_etiquetar_tipo)
    return df


def obtener_resumen_por_tipo():
    df = repo.obtener_resumen_por_tipo()
    if not df.empty:
        df["TIPO_RESPALDO"] = df["TIPO_RESPALDO"].apply(_etiquetar_tipo)
    return df


def obtener_respaldos_con_problemas():
    return repo.obtener_respaldos_con_problemas()
