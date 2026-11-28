-- =====================================================================
-- 04_permisos_modulo6.sql
-- Permisos del Módulo 6 (Mantenimiento Preventivo) para app_dbmonitor.
--
-- Ejecutar conectado como SYS AS SYSDBA:
--   sqlplus / as sysdba @database/scripts/04_permisos_modulo6.sql
--
-- Principio de mínimo privilegio: solo se otorga lo que el módulo usa.
-- =====================================================================

ALTER SESSION SET CONTAINER = XEPDB1;

-- Detección de objetos inválidos y validación del esquema indicado.
GRANT SELECT ON SYS.DBA_OBJECTS TO app_dbmonitor;
GRANT SELECT ON SYS.DBA_USERS   TO app_dbmonitor;

-- Confirmación del recálculo de estadísticas (fecha del último análisis).
GRANT SELECT ON SYS.DBA_TABLES  TO app_dbmonitor;

-- Recálculo de estadísticas con DBMS_STATS.GATHER_SCHEMA_STATS.
-- Sobre el propio esquema basta con EXECUTE; para esquemas ajenos Oracle
-- exige además el privilegio de sistema ANALYZE ANY.
GRANT EXECUTE ON SYS.DBMS_STATS TO app_dbmonitor;
GRANT ANALYZE ANY TO app_dbmonitor;

-- Recompilación con ALTER ... COMPILE sobre objetos de OTROS esquemas.
-- (Los objetos del propio app_dbmonitor se recompilan sin estos privilegios.)
GRANT ALTER ANY PROCEDURE TO app_dbmonitor;  -- procedimientos, funciones y paquetes
GRANT ALTER ANY TRIGGER   TO app_dbmonitor;  -- triggers
GRANT ALTER ANY TYPE      TO app_dbmonitor;  -- tipos

-- NO se otorga ALTER ANY TABLE a propósito: permite modificar la
-- estructura de cualquier tabla y es demasiado amplio para un usuario de
-- monitoreo. Consecuencia: las VISTAS de otros esquemas no se pueden
-- recompilar desde la app; el módulo las reporta como ERROR por
-- privilegios insuficientes. Si el grupo decide asumir ese riesgo en un
-- entorno de pruebas, descomentar:
-- GRANT ALTER ANY TABLE TO app_dbmonitor;

EXIT;
