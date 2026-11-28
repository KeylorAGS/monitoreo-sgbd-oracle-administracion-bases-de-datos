-- Permiso mínimo requerido para que la aplicación pueda abrir una conexión a la instancia Oracle.
GRANT CREATE SESSION TO app_dbmonitor;

-- Módulo 1 - Estado general de la instancia
GRANT SELECT ON V_$INSTANCE TO app_dbmonitor;
GRANT SELECT ON V_$DATABASE TO app_dbmonitor;
GRANT SELECT ON V_$VERSION  TO app_dbmonitor;
GRANT SELECT ON V_$SGAINFO  TO app_dbmonitor;
GRANT SELECT ON V_$PGASTAT  TO app_dbmonitor;
GRANT SELECT ON V_$PDBS     TO app_dbmonitor;

-- Módulo 2 - Monitoreo de rendimiento
GRANT SELECT ON V_$SQLAREA TO app_dbmonitor;
GRANT SELECT ON V_$SESSION TO app_dbmonitor;
GRANT SELECT ON V_$PROCESS TO app_dbmonitor;
GRANT SELECT ON V_$SESSTAT TO app_dbmonitor;
GRANT SELECT ON V_$STATNAME TO app_dbmonitor;