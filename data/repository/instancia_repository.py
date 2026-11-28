from data.connection import ejecutar_consulta
 
SQL_ESTADO_INSTANCIA = """
    SELECT
        host_name,
        instance_name,
        version                                          AS version_instancia,
        status                                            AS estado_instancia,
        database_status,
        startup_time,
        TRUNC(SYSDATE - startup_time)                     AS dias_activo,
        TRUNC(MOD((SYSDATE - startup_time) * 24, 24))      AS horas_activo,
        TRUNC(MOD((SYSDATE - startup_time) * 24 * 60, 60)) AS minutos_activo
    FROM v$instance
"""
 
SQL_VERSION_COMPLETA = """
    SELECT banner AS version_completa
    FROM v$version
    WHERE banner LIKE 'Oracle%'
"""
 
SQL_MEMORIA_SGA = """
    SELECT
        name                          AS componente_memoria,
        ROUND(bytes / 1024 / 1024, 2) AS tamano_mb
    FROM v$sgainfo
    WHERE name IN (
        'Maximum SGA Size', 'Fixed SGA Size', 'Redo Buffers',
        'Buffer Cache Size', 'Shared Pool Size', 'Free SGA Memory Available'
    )
    ORDER BY name
"""
 
SQL_MEMORIA_PGA = """
    SELECT
        name                       AS metrica_pga,
        ROUND(value / 1024 / 1024, 2) AS valor_mb
    FROM v$pgastat
    WHERE name IN ('total PGA allocated', 'maximum PGA allocated')
"""
 
# Para instancias con arquitectura Multitenant (CDB/PDB)
SQL_BASES_DATOS_PDB = """
    SELECT name AS nombre_pdb, open_mode AS estado_apertura
    FROM v$pdbs
    ORDER BY name
"""
 
# Para instancias clásicas (non-CDB)
SQL_BASE_DATOS_CLASICA = """
    SELECT name AS nombre_base_datos, created AS fecha_creacion,
           log_mode AS modo_log, open_mode AS estado_apertura
    FROM v$database
"""
 
 
def obtener_estado_instancia():
    return ejecutar_consulta(SQL_ESTADO_INSTANCIA)
 
 
def obtener_version_completa():
    return ejecutar_consulta(SQL_VERSION_COMPLETA)
 
 
def obtener_memoria_sga():
    return ejecutar_consulta(SQL_MEMORIA_SGA)
 
 
def obtener_memoria_pga():
    return ejecutar_consulta(SQL_MEMORIA_PGA)
 
 
def obtener_bases_datos(es_multitenant: bool = True):
    """
    Devuelve las bases de datos administradas por la instancia.
    """
    if es_multitenant:
        return ejecutar_consulta(SQL_BASES_DATOS_PDB)
    return ejecutar_consulta(SQL_BASE_DATOS_CLASICA)