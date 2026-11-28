-- =====================================================================
-- 02_historial_crecimiento_tabla.sql
-- Crea la tabla donde la aplicación registra fotografías periódicas
-- del tamaño de la base de datos, usada por el Módulo 3 para mostrar
-- el crecimiento a lo largo del tiempo.
--
-- Justificación: Oracle no mantiene historial de tamaño sin el
-- paquete AWR (Diagnostics Pack, licencia aparte que Oracle XE no
-- incluye). Se documenta este mecanismo propio como alternativa,
-- construido con datos reales obtenidos directamente del SGBD.
--
-- Ejecutar UNA SOLA VEZ, conectado como app_dbmonitor (o el usuario
-- de la aplicación).
-- =====================================================================

CREATE TABLE crecimiento_bd (
    id                NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    registrado_en     TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL,
    tamano_datos_mb   NUMBER(12, 2) NOT NULL,
    tamano_temporal_mb NUMBER(12, 2) NOT NULL
);

COMMENT ON TABLE crecimiento_bd IS
    'Historial propio de tamaño de la base de datos, registrado por la aplicación de monitoreo (Módulo 3).';

-- =====================================================================
-- Permisos adicionales requeridos para que app_dbmonitor pueda crear
-- y usar esta tabla (ejecutar conectado como DBA / SYSTEM):
--
--   GRANT CREATE TABLE TO app_dbmonitor;
--   ALTER USER app_dbmonitor QUOTA UNLIMITED ON USERS;
--
-- (Ajustar el nombre del tablespace si no usan USERS).
-- =====================================================================
