-- 1. Identificación del servidor, instancia, tipo y versión del SGBD
SELECT
    host_name,
    instance_name,
    version                                        AS version_instancia,
    status                                          AS estado_instancia,
    database_status,
    startup_time,
    TRUNC(SYSDATE - startup_time)                   AS dias_activo,
    TRUNC(MOD((SYSDATE - startup_time) * 24, 24))    AS horas_activo,
    TRUNC(MOD((SYSDATE - startup_time) * 24 * 60, 60)) AS minutos_activo
FROM v$instance;
 

-- 2. Nombre completo de la versión del motor
SELECT banner AS version_completa
FROM v$version
WHERE banner LIKE 'Oracle%';
 
 

-- 3. Memoria asignada a la instancia 
SELECT
    name                              AS componente_memoria,
    ROUND(bytes / 1024 / 1024, 2)     AS tamano_mb
FROM v$sgainfo
WHERE name IN (
    'Maximum SGA Size',
    'Fixed SGA Size',
    'Redo Buffers',
    'Buffer Cache Size',
    'Shared Pool Size',
    'Free SGA Memory Available'
)
ORDER BY name;
 

-- 4. Memoria PGA 
SELECT
    name                              AS metrica_pga,
    ROUND(value / 1024 / 1024, 2)     AS valor_mb
FROM v$pgastat
WHERE name IN (
    'total PGA allocated',
    'total PGA used for auto workareas',
    'maximum PGA allocated'
);
 
-- 5. Resumen combinado de memoria
SELECT
    (SELECT ROUND(SUM(value)/1024/1024, 2)
       FROM v$sga)                                AS sga_total_mb,
    (SELECT ROUND(value/1024/1024, 2)
       FROM v$pgastat
      WHERE name = 'total PGA allocated')          AS pga_total_mb
FROM dual;
 
-- 6. Bases de datos 
SELECT
    name        AS nombre_pdb,
    open_mode   AS estado_apertura,
    restricted  AS modo_restringido
FROM v$pdbs
ORDER BY name;
 
-- Caso Oracle sin arquitectura Multitenant (instancia clásica, non-CDB):
SELECT
    name        AS nombre_base_datos,
    created     AS fecha_creacion,
    log_mode    AS modo_log,
    open_mode   AS estado_apertura
FROM v$database;
 