-- modulo2_rendimiento.sql
-- Consultas administrativas del Módulo 2: Monitoreo de Rendimiento
-- Vistas utilizadas: V$SQLAREA, V$SESSION, V$PROCESS, V$SESSTAT, V$STATNAME

-- 1. Consultas SQL con mayor consumo de CPU (Top N)
--    Se excluyen SYS/SYSTEM para enfocarse en la carga de la aplicación.
SELECT *
FROM (
    SELECT
        sql_id,
        SUBSTR(sql_text, 1, 100)        AS texto_sql,
        parsing_schema_name             AS esquema,
        executions                      AS ejecuciones,
        ROUND(cpu_time / 1000000, 3)    AS cpu_segundos,
        ROUND(elapsed_time / 1000000, 3) AS tiempo_transcurrido_segundos,
        buffer_gets,
        disk_reads
    FROM v$sqlarea
    WHERE parsing_schema_name NOT IN ('SYS', 'SYSTEM')
    ORDER BY cpu_time DESC
)
WHERE ROWNUM <= 15;


-- 2. Tiempo promedio de ejecución por consulta (solo las que ya se ejecutaron)
SELECT *
FROM (
    SELECT
        sql_id,
        SUBSTR(sql_text, 1, 100)                                  AS texto_sql,
        executions                                                AS ejecuciones,
        ROUND(elapsed_time / 1000000, 3)                          AS tiempo_total_segundos,
        ROUND((elapsed_time / NULLIF(executions, 0)) / 1000000, 4) AS tiempo_promedio_segundos
    FROM v$sqlarea
    WHERE executions > 0
      AND parsing_schema_name NOT IN ('SYS', 'SYSTEM')
    ORDER BY tiempo_promedio_segundos DESC
)
WHERE ROWNUM <= 15;


-- 3. Sesiones activas de usuario (excluye procesos internos del sistema)
SELECT
    sid,
    serial#                AS numero_serie,
    username                AS usuario,
    status                  AS estado,
    machine                 AS maquina,
    program                 AS programa,
    logon_time               AS hora_conexion,
    last_call_et            AS segundos_desde_ultima_actividad
FROM v$session
WHERE type = 'USER'
  AND username IS NOT NULL
ORDER BY last_call_et DESC;


-- 4. Sesiones bloqueadas: relaciona cada sesión bloqueada con su bloqueadora
SELECT
    bloqueada.sid              AS sid_bloqueada,
    bloqueada.serial#          AS serial_bloqueada,
    bloqueada.username         AS usuario_bloqueado,
    bloqueada.blocking_session AS sid_bloqueadora,
    bloqueadora.username       AS usuario_bloqueador,
    bloqueada.seconds_in_wait  AS segundos_esperando,
    bloqueada.event            AS evento_espera
FROM v$session bloqueada
LEFT JOIN v$session bloqueadora
    ON bloqueada.blocking_session = bloqueadora.sid
WHERE bloqueada.blocking_session IS NOT NULL;


-- 5. Procesos con mayor consumo de memoria (PGA)
SELECT *
FROM (
    SELECT
        p.spid                                  AS pid_sistema_operativo,
        s.sid,
        s.username                              AS usuario,
        s.program                               AS programa,
        ROUND(p.pga_used_mem / 1024 / 1024, 2)  AS pga_usada_mb,
        ROUND(p.pga_alloc_mem / 1024 / 1024, 2) AS pga_asignada_mb,
        ROUND(p.pga_max_mem / 1024 / 1024, 2)   AS pga_maxima_mb
    FROM v$process p
    JOIN v$session s ON p.addr = s.paddr
    WHERE s.username IS NOT NULL
    ORDER BY p.pga_used_mem DESC
)
WHERE ROWNUM <= 10;


-- 6. Sesiones con mayor consumo acumulado de CPU
SELECT *
FROM (
    SELECT
        s.sid,
        s.username             AS usuario,
        s.program               AS programa,
        ROUND(st.value / 100, 2) AS cpu_segundos
    FROM v$session s
    JOIN v$sesstat st ON s.sid = st.sid
    JOIN v$statname sn ON st.statistic# = sn.statistic#
    WHERE sn.name = 'CPU used by this session'
      AND s.username IS NOT NULL
      AND st.value > 0
    ORDER BY st.value DESC
)
WHERE ROWNUM <= 10;