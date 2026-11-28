from data.connection import ejecutar_consulta, ejecutar_consulta_root

# NOTA: V$RMAN_BACKUP_JOB_DETAILS se consulta contra el CDB ROOT, porque
# los respaldos con RMAN se registran a nivel de todo el contenedor, no
# del PDB. V$BACKUP_SET sí es visible desde el PDB, así que esa se deja
# en la conexión normal.

SQL_ULTIMO_RESPALDO_EXITOSO = """
    SELECT * FROM (
        SELECT
            session_key                                     AS id_sesion,
            input_type                                       AS tipo_entrada,
            status                                            AS estado,
            start_time                                        AS fecha_inicio,
            end_time                                          AS fecha_fin,
            ROUND((end_time - start_time) * 24 * 60, 2)       AS duracion_minutos,
            ROUND(output_bytes / 1024 / 1024, 2)              AS tamano_salida_mb
        FROM v$rman_backup_job_details
        WHERE status = 'COMPLETED'
        ORDER BY end_time DESC
    )
    WHERE ROWNUM = 1
"""

SQL_HISTORIAL_RESPALDOS = """
    SELECT * FROM (
        SELECT
            session_key                                 AS id_sesion,
            input_type                                   AS tipo_entrada,
            status                                        AS estado,
            start_time                                    AS fecha_inicio,
            end_time                                      AS fecha_fin,
            ROUND((end_time - start_time) * 24 * 60, 2)   AS duracion_minutos,
            ROUND(output_bytes / 1024 / 1024, 2)          AS tamano_salida_mb
        FROM v$rman_backup_job_details
        ORDER BY start_time DESC
    )
    WHERE ROWNUM <= :limite
"""

SQL_RESUMEN_POR_TIPO = """
    SELECT
        backup_type                                AS tipo_respaldo,
        COUNT(*)                                    AS cantidad_respaldos,
        MAX(completion_time)                        AS ultimo_respaldo_de_este_tipo
    FROM v$backup_set
    GROUP BY backup_type
    ORDER BY ultimo_respaldo_de_este_tipo DESC
"""

SQL_RESPALDOS_CON_PROBLEMAS = """
    SELECT
        session_key                                     AS id_sesion,
        input_type                                       AS tipo_entrada,
        status                                            AS estado,
        start_time                                        AS fecha_inicio,
        end_time                                          AS fecha_fin
    FROM v$rman_backup_job_details
    WHERE status != 'COMPLETED'
    ORDER BY start_time DESC
"""


def obtener_ultimo_respaldo_exitoso():
    return ejecutar_consulta_root(SQL_ULTIMO_RESPALDO_EXITOSO)


def obtener_historial_respaldos(limite: int = 20):
    return ejecutar_consulta_root(SQL_HISTORIAL_RESPALDOS, {"limite": limite})


def obtener_resumen_por_tipo():
    return ejecutar_consulta(SQL_RESUMEN_POR_TIPO)


def obtener_respaldos_con_problemas():
    return ejecutar_consulta_root(SQL_RESPALDOS_CON_PROBLEMAS)
