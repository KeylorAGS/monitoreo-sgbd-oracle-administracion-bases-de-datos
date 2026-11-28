-- Permisos del Modulo 5 (Auditoria) para app_dbmonitor.
-- Ejecutar conectado como SYS AS SYSDBA:
--   sqlplus -S / as sysdba @database/scripts/03_permisos_modulo5.sql

ALTER SESSION SET CONTAINER = XEPDB1;

-- Usuarios registrados (pestaña Usuarios).
GRANT SELECT ON SYS.DBA_USERS TO app_dbmonitor;

-- Roles disponibles y roles por usuario (pestaña Roles).
GRANT SELECT ON SYS.DBA_ROLES TO app_dbmonitor;
GRANT SELECT ON SYS.DBA_ROLE_PRIVS TO app_dbmonitor;

-- Privilegios de sistema y de objetos (pestaña Privilegios).
GRANT SELECT ON SYS.DBA_SYS_PRIVS TO app_dbmonitor;
GRANT SELECT ON SYS.DBA_TAB_PRIVS TO app_dbmonitor;

-- Objetos inválidos y sus errores de compilación (pestaña Objetos inválidos).
GRANT SELECT ON SYS.DBA_OBJECTS TO app_dbmonitor;
GRANT SELECT ON SYS.DBA_ERRORS TO app_dbmonitor;

-- Para crear la vista de prueba de objetos inválidos.
GRANT CREATE VIEW TO app_dbmonitor;

EXIT;
