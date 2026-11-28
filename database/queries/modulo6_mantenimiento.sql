-- modulo6_mantenimiento.sql
-- Consultas y operaciones administrativas del Módulo 6: Mantenimiento Preventivo
-- Vistas/paquetes utilizados: DBA_OBJECTS, DBA_USERS, DBA_TABLES, DBMS_STATS

-- 1. Detección de objetos inválidos (esquema opcional con NVL; :limite acota el resultado)
SELECT
    owner                                           AS esquema,
    object_name                                     AS nombre_objeto,
    object_type                                     AS tipo_objeto,
    TO_CHAR(created, 'YYYY-MM-DD HH24:MI:SS')       AS fecha_creacion,
    TO_CHAR(last_ddl_time, 'YYYY-MM-DD HH24:MI:SS') AS ultima_modificacion,
    status                                          AS estado
FROM dba_objects
WHERE status = 'INVALID'
  AND owner = NVL(:esquema, owner)
ORDER BY owner, object_type, object_name
FETCH FIRST :limite ROWS ONLY;


-- 2. Validar que el esquema indicado exista
SELECT COUNT(*) AS total
FROM dba_users
WHERE username = :esquema;


-- 3. Recalcular estadísticas de un esquema (se invoca desde Python con callproc)
--    BEGIN
--        DBMS_STATS.GATHER_SCHEMA_STATS(:esquema);
--    END;


-- 4. Confirmación del recálculo: cantidad de tablas y fecha del último análisis
SELECT
    COUNT(*)                                             AS total_tablas,
    COUNT(last_analyzed)                                 AS tablas_con_estadisticas,
    TO_CHAR(MAX(last_analyzed), 'YYYY-MM-DD HH24:MI:SS') AS ultimo_analisis
FROM dba_tables
WHERE owner = :esquema;


-- 5. Recompilación: por cada objeto inválido la aplicación ejecuta la sentencia
--    que corresponde a su tipo (el nombre sale de la consulta 1, entrecomillado):
--      ALTER PROCEDURE "OWNER"."NOMBRE" COMPILE
--      ALTER FUNCTION  "OWNER"."NOMBRE" COMPILE
--      ALTER PACKAGE   "OWNER"."NOMBRE" COMPILE          -- tipo PACKAGE
--      ALTER PACKAGE   "OWNER"."NOMBRE" COMPILE BODY     -- tipo PACKAGE BODY
--      ALTER TRIGGER   "OWNER"."NOMBRE" COMPILE
--      ALTER VIEW      "OWNER"."NOMBRE" COMPILE
--      ALTER TYPE      "OWNER"."NOMBRE" COMPILE [BODY]
--    Después se repite la consulta 1 para confirmar cuáles quedaron válidos.
