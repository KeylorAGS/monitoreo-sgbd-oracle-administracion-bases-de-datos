"""
Acceso a datos del Módulo 6: Mantenimiento Preventivo.

- Detección de objetos inválidos (DBA_OBJECTS).
- Recálculo de estadísticas (DBMS_STATS.GATHER_SCHEMA_STATS).
- Recompilación de objetos inválidos (sentencias ALTER ... COMPILE).

Todas las consultas usan variables bind; el único SQL dinámico es el
ALTER ... COMPILE, cuyo nombre de objeto sale del propio diccionario de
datos (nunca del texto escrito por el usuario) y se entrecomilla.
"""
import oracledb
import pandas as pd

from data.connection import ejecutar_consulta, obtener_conexion


class OperacionMantenimientoError(Exception):
    """Error de una operación de mantenimiento ejecutada en Oracle
    (ej. privilegios insuficientes). Lleva el mensaje ORA- original."""


SQL_OBJETOS_INVALIDOS = """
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
    FETCH FIRST :limite ROWS ONLY
"""

SQL_EXISTE_ESQUEMA = """
    SELECT COUNT(*) AS total
    FROM dba_users
    WHERE username = :esquema
"""

SQL_RESUMEN_ESTADISTICAS = """
    SELECT
        COUNT(*)                                             AS total_tablas,
        COUNT(last_analyzed)                                 AS tablas_con_estadisticas,
        TO_CHAR(MAX(last_analyzed), 'YYYY-MM-DD HH24:MI:SS') AS ultimo_analisis
    FROM dba_tables
    WHERE owner = :esquema
"""

# Tipos que Oracle permite recompilar con ALTER <tipo> ... COMPILE.
TIPOS_RECOMPILABLES = {
    "PROCEDURE", "FUNCTION", "PACKAGE", "TRIGGER",
    "VIEW", "TYPE", "MATERIALIZED VIEW",
}


def obtener_objetos_invalidos(esquema: str | None = None, limite: int = 500) -> pd.DataFrame:
    """Objetos con estado INVALID, opcionalmente filtrados por esquema."""
    return ejecutar_consulta(SQL_OBJETOS_INVALIDOS, {"esquema": esquema, "limite": limite})


def existe_esquema(esquema: str) -> bool:
    df = ejecutar_consulta(SQL_EXISTE_ESQUEMA, {"esquema": esquema})
    return int(df.iloc[0]["TOTAL"]) > 0


def obtener_resumen_estadisticas(esquema: str) -> pd.DataFrame:
    """Cantidad de tablas del esquema y fecha del último análisis (confirmación)."""
    return ejecutar_consulta(SQL_RESUMEN_ESTADISTICAS, {"esquema": esquema})


def recalcular_estadisticas_esquema(esquema: str) -> None:
    """
    Ejecuta DBMS_STATS.GATHER_SCHEMA_STATS sobre el esquema indicado.
    Lanza OperacionMantenimientoError con el mensaje de Oracle si falla.
    """
    with obtener_conexion() as conexion:
        cursor = conexion.cursor()
        try:
            cursor.callproc("DBMS_STATS.GATHER_SCHEMA_STATS", [esquema])
        except oracledb.Error as e:
            raise OperacionMantenimientoError(str(e).strip())
        finally:
            cursor.close()


def _identificador(nombre: str) -> str:
    """Entrecomilla un identificador de Oracle (duplicando comillas internas)."""
    return '"' + nombre.replace('"', '""') + '"'


def _sentencia_compilar(esquema: str, nombre: str, tipo: str) -> str | None:
    """Arma el ALTER ... COMPILE adecuado al tipo de objeto, o None si no aplica."""
    objeto = f"{_identificador(esquema)}.{_identificador(nombre)}"

    if tipo == "PACKAGE BODY":
        return f"ALTER PACKAGE {objeto} COMPILE BODY"
    if tipo == "TYPE BODY":
        return f"ALTER TYPE {objeto} COMPILE BODY"
    if tipo == "SYNONYM":
        if esquema == "PUBLIC":
            return f"ALTER PUBLIC SYNONYM {_identificador(nombre)} COMPILE"
        return f"ALTER SYNONYM {objeto} COMPILE"
    if tipo in TIPOS_RECOMPILABLES:
        return f"ALTER {tipo} {objeto} COMPILE"
    return None


def _primera_linea(error: Exception) -> str:
    lineas = str(error).strip().splitlines()
    return lineas[0] if lineas else "Error desconocido"


def recompilar_objetos_invalidos(esquema: str | None = None, limite: int = 200) -> dict:
    """
    Recompila los objetos INVALID (de un esquema o de toda la base) con
    ALTER ... COMPILE, uno por uno, y verifica el resultado real
    consultando de nuevo DBA_OBJECTS.

    Devuelve un diccionario con:
      - detalle: DataFrame con el resultado por objeto
      - total_intentados, recompilados, siguen_invalidos, con_error,
        no_soportados
      - truncado: True si había más objetos que el límite
    """
    # Se pide limite + 1 para saber si quedaron objetos fuera.
    invalidos = obtener_objetos_invalidos(esquema, limite + 1)
    truncado = len(invalidos) > limite
    invalidos = invalidos.head(limite)

    columnas_detalle = ["ESQUEMA", "NOMBRE_OBJETO", "TIPO_OBJETO", "RESULTADO", "DETALLE"]
    if invalidos.empty:
        return {
            "detalle": pd.DataFrame(columns=columnas_detalle),
            "total_intentados": 0, "recompilados": 0, "siguen_invalidos": 0,
            "con_error": 0, "no_soportados": 0, "truncado": False,
        }

    objetos = list(
        invalidos[["ESQUEMA", "NOMBRE_OBJETO", "TIPO_OBJETO"]].itertuples(index=False, name=None)
    )

    # 1) Intentar la recompilación de cada objeto, guardando el error si hay.
    intentos = []  # (esquema, nombre, tipo, error_o_None, soportado)
    with obtener_conexion() as conexion:
        cursor = conexion.cursor()
        try:
            for dueno, nombre, tipo in objetos:
                sentencia = _sentencia_compilar(dueno, nombre, tipo)
                if sentencia is None:
                    intentos.append((dueno, nombre, tipo, None, False))
                    continue
                try:
                    cursor.execute(sentencia)
                    intentos.append((dueno, nombre, tipo, None, True))
                except oracledb.Error as e:
                    intentos.append((dueno, nombre, tipo, _primera_linea(e), True))
        finally:
            cursor.close()

    # 2) Verificar el resultado real: qué sigue inválido después de compilar.
    restantes_df = obtener_objetos_invalidos(esquema, 100000)
    restantes = set(
        restantes_df[["ESQUEMA", "NOMBRE_OBJETO", "TIPO_OBJETO"]].itertuples(index=False, name=None)
    )

    filas = []
    for dueno, nombre, tipo, error, soportado in intentos:
        if not soportado:
            resultado, detalle = "NO SOPORTADO", "Tipo de objeto sin ALTER ... COMPILE"
        elif error is not None:
            resultado, detalle = "ERROR", error
        elif (dueno, nombre, tipo) in restantes:
            resultado, detalle = "SIGUE INVÁLIDO", "Compiló con errores; revisar DBA_ERRORS"
        else:
            resultado, detalle = "RECOMPILADO", "Estado VALID"
        filas.append((dueno, nombre, tipo, resultado, detalle))

    detalle_df = pd.DataFrame(filas, columns=columnas_detalle)
    conteo = detalle_df["RESULTADO"].value_counts()
    return {
        "detalle": detalle_df,
        "total_intentados": len(detalle_df),
        "recompilados": int(conteo.get("RECOMPILADO", 0)),
        "siguen_invalidos": int(conteo.get("SIGUE INVÁLIDO", 0)),
        "con_error": int(conteo.get("ERROR", 0)),
        "no_soportados": int(conteo.get("NO SOPORTADO", 0)),
        "truncado": truncado,
    }
