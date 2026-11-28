-- =====================================================================
-- 05_demo_objetos_invalidos.sql  (OPCIONAL - solo para pruebas/demostración)
-- Crea un objeto inválido real para demostrar los Módulos 5 y 6.
--
-- REQUISITO PREVIO (una sola vez, conectado como SYS AS SYSDBA):
--   ALTER SESSION SET CONTAINER = XEPDB1;
--   GRANT CREATE PROCEDURE TO app_dbmonitor;
-- (Opcional, al terminar la demo:  REVOKE CREATE PROCEDURE FROM app_dbmonitor;)
--
-- Ejecutar conectado como app_dbmonitor (no como DBA):
--   sqlplus app_dbmonitor@localhost:1521/XEPDB1 "@database/scripts/05_demo_objetos_invalidos.sql"
--
-- El script se puede ejecutar varias veces: limpia primero lo que haya
-- quedado de una ejecución anterior.
--
-- Flujo de la demostración:
--   1. Este script deja SP_PRUEBA_M6 en estado INVALID.
--   2. En el Módulo 6, pestaña "Objetos inválidos": aparece SP_PRUEBA_M6.
--   3. Ejecutar "Recompilación" -> resultado SIGUE INVÁLIDO (falta la tabla).
--   4. Crear de nuevo la tabla:  CREATE TABLE tabla_prueba_m6 (id NUMBER);
--   5. Ejecutar "Recompilación" otra vez -> resultado RECOMPILADO.
--   6. Limpieza:  DROP PROCEDURE sp_prueba_m6;  DROP TABLE tabla_prueba_m6;
-- =====================================================================

-- Limpieza de ejecuciones anteriores (ORA-04043 / ORA-00942 = no existe).
BEGIN
    EXECUTE IMMEDIATE 'DROP PROCEDURE sp_prueba_m6';
EXCEPTION
    WHEN OTHERS THEN
        IF SQLCODE NOT IN (-4043, -942) THEN RAISE; END IF;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE tabla_prueba_m6';
EXCEPTION
    WHEN OTHERS THEN
        IF SQLCODE NOT IN (-4043, -942) THEN RAISE; END IF;
END;
/

CREATE TABLE tabla_prueba_m6 (id NUMBER);

CREATE OR REPLACE PROCEDURE sp_prueba_m6 AS
    v_total NUMBER;
BEGIN
    SELECT COUNT(*) INTO v_total FROM tabla_prueba_m6;
END;
/

-- Al eliminar la tabla, el procedimiento dependiente pasa a INVALID.
DROP TABLE tabla_prueba_m6;

SELECT object_name, object_type, status
FROM user_objects
WHERE object_name = 'SP_PRUEBA_M6';
