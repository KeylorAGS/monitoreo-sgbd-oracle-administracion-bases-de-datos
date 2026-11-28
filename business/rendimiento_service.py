from data.repository import rendimiento_repository as repo

# Umbral usado para marcar una consulta como "lenta" en el promedio de ejecución.
UMBRAL_TIEMPO_PROMEDIO_SEGUNDOS = 1.0


def obtener_consultas_mayor_consumo(limite: int = 15):
    """Consultas SQL con mayor consumo de CPU, ordenadas de mayor a menor."""
    return repo.obtener_top_sql_por_consumo(limite)


def obtener_tiempos_promedio_ejecucion(limite: int = 15):
    """
    Tiempo promedio de ejecución por consulta. Agrega una columna booleana
    ES_LENTA para resaltar en la interfaz las consultas por encima del umbral.
    """
    df = repo.obtener_tiempo_promedio_sql(limite)
    if not df.empty:
        df["ES_LENTA"] = df["TIEMPO_PROMEDIO_SEGUNDOS"] > UMBRAL_TIEMPO_PROMEDIO_SEGUNDOS
    return df


def obtener_sesiones_activas():
    """Sesiones de usuario actualmente activas en la instancia."""
    return repo.obtener_sesiones_activas()


def obtener_sesiones_bloqueadas() -> dict:
    """
    Devuelve un resumen interpretado de bloqueos: si existen o no,
    y el detalle de cada relación bloqueada/bloqueadora.
    """
    df = repo.obtener_sesiones_bloqueadas()
    return {
        "hay_bloqueos": not df.empty,
        "cantidad": len(df),
        "detalle": df,
    }


def obtener_procesos_top_recursos(limite: int = 10) -> dict:
    """Combina el consumo de memoria (PGA) y de CPU por sesión/proceso."""
    return {
        "memoria": repo.obtener_procesos_mayor_memoria(limite),
        "cpu": repo.obtener_sesiones_mayor_cpu(limite),
    }