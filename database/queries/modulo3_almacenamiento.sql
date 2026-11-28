-- modulo3_almacenamiento.sql
-- Consultas administrativas del Módulo 3: Gestión del Almacenamiento
-- Vistas utilizadas: DBA_DATA_FILES, DBA_FREE_SPACE, DBA_TEMP_FILES, DBA_SEGMENTS

-- 1. Espacio utilizado y disponible por tablespace
SELECT
    df.tablespace_name                                              AS tablespace,
    ROUND(df.bytes_total / 1024 / 1024, 2)                          AS tamano_total_mb,
    ROUND(NVL(fs.bytes_free, 0) / 1024 / 1024, 2)                   AS espacio_libre_mb,
    ROUND((df.bytes_total - NVL(fs.bytes_free, 0)) / 1024 / 1024, 2) AS espacio_usado_mb,
    ROUND(((df.bytes_total - NVL(fs.bytes_free, 0)) / df.bytes_total) * 100, 2) AS porcentaje_usado
FROM
    (SELECT tablespace_name, SUM(bytes) AS bytes_total
     FROM dba_data_files
     GROUP BY tablespace_name) df
LEFT JOIN
    (SELECT tablespace_name, SUM(bytes) AS bytes_free
     FROM dba_free_space
     GROUP BY tablespace_name) fs
ON df.tablespace_name = fs.tablespace_name
ORDER BY porcentaje_usado DESC;


-- 2. Tamaño actual de la base de datos (archivos de datos + archivos temporales)
SELECT
    ROUND((
        (SELECT NVL(SUM(bytes), 0) FROM dba_data_files) +
        (SELECT NVL(SUM(bytes), 0) FROM dba_temp_files)
    ) / 1024 / 1024, 2) AS tamano_datos_mb,
    ROUND((SELECT NVL(SUM(bytes), 0) FROM dba_data_files) / 1024 / 1024, 2)  AS tamano_solo_datos_mb,
    ROUND((SELECT NVL(SUM(bytes), 0) FROM dba_temp_files) / 1024 / 1024, 2)  AS tamano_temporal_mb
FROM dual;


-- 3. Archivos de datos (nombre, tablespace, tamaño, autoextensible)
SELECT
    file_name                              AS nombre_archivo,
    tablespace_name                        AS tablespace,
    ROUND(bytes / 1024 / 1024, 2)          AS tamano_mb,
    ROUND(maxbytes / 1024 / 1024, 2)       AS tamano_maximo_mb,
    autoextensible                         AS autoextensible,
    status                                 AS estado
FROM dba_data_files
ORDER BY bytes DESC;


-- 4. Objetos (tablas, índices, etc.) con mayor consumo de almacenamiento
SELECT * FROM (
    SELECT
        owner                          AS esquema,
        segment_name                   AS nombre_objeto,
        segment_type                   AS tipo_objeto,
        tablespace_name                AS tablespace,
        ROUND(bytes / 1024 / 1024, 2)  AS tamano_mb
    FROM dba_segments
    WHERE owner NOT IN ('SYS', 'SYSTEM')
    ORDER BY bytes DESC
)
WHERE ROWNUM <= :limite;


-- 5. Crecimiento de la base de datos: historial propio (ver 02_historial_crecimiento_tabla.sql)
-- Inserta una fotografía del tamaño actual
INSERT INTO crecimiento_bd (tamano_datos_mb, tamano_temporal_mb)
VALUES (:tamano_datos_mb, :tamano_temporal_mb);

-- Consulta del historial de crecimiento registrado
SELECT
    registrado_en                              AS fecha_registro,
    tamano_datos_mb                            AS tamano_datos_mb,
    tamano_temporal_mb                         AS tamano_temporal_mb,
    (tamano_datos_mb + tamano_temporal_mb)     AS tamano_total_mb
FROM crecimiento_bd
ORDER BY registrado_en ASC;
