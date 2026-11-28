-- Crea los usuarios de Oracle de la app: C##APP_BACKUP en el CDB root (XE)
-- y app_dbmonitor en el PDB (XEPDB1). Ejecutar una sola vez, como SYS AS SYSDBA.
--
-- Despues, ejecutar en orden: 01_permisos_dba.sql y permisos_modulo3_modulo4.sql
-- (como DBA en XEPDB1), y 02_historial_crecimiento_tabla.sql (como app_dbmonitor).
--
-- Las contraseñas de abajo son de ejemplo. Cambiarlas antes de usar este
-- script y nunca subir las reales al repositorio.

-- Verificacion previa (ejecutar a mano antes de seguir):
--   SELECT name, open_mode FROM v$pdbs;
-- Si XEPDB1 esta en MOUNTED, abrirlo con:
--   ALTER PLUGGABLE DATABASE XEPDB1 OPEN;


-- Bloque 1: usuario comun en el CDB root, para el Modulo 4 (Respaldo).
ALTER SESSION SET CONTAINER = CDB$ROOT;

CREATE USER C##APP_BACKUP IDENTIFIED BY CambiarEstaClave_1
    CONTAINER = ALL;

GRANT CREATE SESSION TO C##APP_BACKUP CONTAINER = ALL;
GRANT SELECT ON V_$RMAN_BACKUP_JOB_DETAILS TO C##APP_BACKUP CONTAINER = ALL;
GRANT SELECT ON V_$BACKUP_SET              TO C##APP_BACKUP CONTAINER = ALL;


-- Bloque 2: usuario de la app dentro del PDB.
ALTER SESSION SET CONTAINER = XEPDB1;

CREATE USER app_dbmonitor IDENTIFIED BY CambiarEstaClave_2;

GRANT CREATE SESSION TO app_dbmonitor;

-- El resto de permisos de app_dbmonitor va en 01_permisos_dba.sql,
-- permisos_modulo3_modulo4.sql y 03_permisos_modulo5.sql.


-- Recordatorio: cambiar las contraseñas de ejemplo antes de usar este
-- script, y reflejarlas solo en el .env local (nunca en el repositorio).
