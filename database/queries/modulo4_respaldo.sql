-- modulo4_respaldo.sql
-- Consultas administrativas del Módulo 4: Respaldo y Recuperación
-- Vistas utilizadas: V$RMAN_BACKUP_JOB_DETAILS, V$BACKUP_SET
--
-- IMPORTANTE: estas vistas solo tienen datos si se han ejecutado
-- respaldos con RMAN sobre esta instancia. Si están vacías, correr
-- al menos un respaldo de prueba, por ejemplo desde rman:
--   RMAN> BACKUP DATABASE;
--   RMAN> BACKUP ARCHIVELOG ALL;

-- 1. Último respaldo exitoso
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
WHERE ROWNUM = 1;


-- 2. Historial básico de respaldos (últimos N)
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
WHERE ROWNUM <= :limite;


-- 3. Tipo de respaldo realizado (resumen por tipo, usando V$BACKUP_SET)
--    backup_type: 'D' = Completo (Full), 'I' = Incremental, 'L' = Log de archivo
SELECT
    backup_type                                AS tipo_respaldo,
    COUNT(*)                                    AS cantidad_respaldos,
    MAX(completion_time)                        AS ultimo_respaldo_de_este_tipo
FROM v$backup_set
GROUP BY backup_type
ORDER BY ultimo_respaldo_de_este_tipo DESC;


-- 4. Respaldos con errores o advertencias (para alertar al administrador)
SELECT
    session_key                                     AS id_sesion,
    input_type                                       AS tipo_entrada,
    status                                            AS estado,
    start_time                                        AS fecha_inicio,
    end_time                                          AS fecha_fin
FROM v$rman_backup_job_details
WHERE status != 'COMPLETED'
ORDER BY start_time DESC;
