-- Módulo 3 - Gestión del Almacenamiento
GRANT SELECT ON DBA_DATA_FILES  TO app_dbmonitor;
GRANT SELECT ON DBA_FREE_SPACE  TO app_dbmonitor;
GRANT SELECT ON DBA_TEMP_FILES  TO app_dbmonitor;
GRANT SELECT ON DBA_SEGMENTS    TO app_dbmonitor;
GRANT CREATE SEQUENCE TO app_dbmonitor;

-- Módulo 3 - Historial de crecimiento (tabla propia de la aplicación)
-- Ejecutar conectado como DBA/SYSTEM:
GRANT CREATE TABLE TO app_dbmonitor;
ALTER USER app_dbmonitor QUOTA UNLIMITED ON USERS;
-- Luego ejecutar, conectado como app_dbmonitor:
--   database/scripts/02_historial_crecimiento_tabla.sql

-- Módulo 4 - Respaldo y Recuperación
-- NOTA: el Módulo 4 se conecta al CDB root (no al PDB) para leer
-- V$RMAN_BACKUP_JOB_DETAILS, porque los respaldos con RMAN se registran
-- a nivel de todo el contenedor (ver data/connection.py,
-- obtener_conexion_root(), y ORACLE_DSN_ROOT en .env). Esa conexión usa
-- el usuario común C##APP_BACKUP, no app_dbmonitor, y sus permisos
-- reales sobre V_$RMAN_BACKUP_JOB_DETAILS y V_$BACKUP_SET se otorgan en
-- database/scripts/00_crear_usuarios.sql (CONTAINER = ALL), no aquí.
-- Los GRANT siguientes se dejan para que app_dbmonitor también pueda
-- consultar estas vistas si en algún momento se conecta al PDB; hoy el
-- código del Módulo 4 no los usa para V$RMAN_BACKUP_JOB_DETAILS.
GRANT SELECT ON V_$RMAN_BACKUP_JOB_DETAILS TO app_dbmonitor;
GRANT SELECT ON V_$BACKUP_SET              TO app_dbmonitor;
