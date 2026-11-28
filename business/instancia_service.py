from data.repository import instancia_repository as repo


def obtener_resumen_instancia() -> dict:
    """
    Combina y procesa la información de estado, versión y memoria
    de la instancia en una sola estructura.
    """
    df_estado = repo.obtener_estado_instancia()
    df_version = repo.obtener_version_completa()
    df_sga = repo.obtener_memoria_sga()
    df_pga = repo.obtener_memoria_pga()

    if df_estado.empty:
        raise ValueError("No se pudo obtener información.")

    fila = df_estado.iloc[0]

    uptime_texto = f"{fila['DIAS_ACTIVO']}d {fila['HORAS_ACTIVO']}h {fila['MINUTOS_ACTIVO']}m"

    # IMPORTANTE: estos textos deben coincidir EXACTAMENTE con los valores
    # que devuelve Oracle en v$sgainfo.name y v$pgastat.name
    # (ver data/repository/instancia_repository.py).
    sga_total_mb = round(
        df_sga.loc[df_sga["COMPONENTE_MEMORIA"] == "Maximum SGA Size", "TAMANO_MB"].sum(), 2
    )
    pga_asignada_mb = round(
        df_pga.loc[df_pga["METRICA_PGA"] == "total PGA allocated", "VALOR_MB"].sum(), 2
    )

    return {
        "servidor": fila["HOST_NAME"],
        "instancia": fila["INSTANCE_NAME"],
        "version": df_version.iloc[0]["VERSION_COMPLETA"] if not df_version.empty else fila["VERSION_INSTANCIA"],
        "estado": fila["ESTADO_INSTANCIA"],
        "estado_bd": fila["DATABASE_STATUS"],
        "inicio": fila["STARTUP_TIME"],
        "uptime": uptime_texto,
        "sga_total_mb": sga_total_mb,
        "pga_asignada_mb": pga_asignada_mb,
        "detalle_sga": df_sga,
    }


def obtener_bases_datos_administradas(es_multitenant: bool = True):
    """Devuelve la lista de bases de datos"""
    return repo.obtener_bases_datos(es_multitenant=es_multitenant)