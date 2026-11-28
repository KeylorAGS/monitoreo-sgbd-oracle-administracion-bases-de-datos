-- modulo5_auditoria.sql
-- Consultas administrativas del Módulo 5: Auditoría
-- Vistas utilizadas: DBA_USERS, DBA_ROLES, DBA_ROLE_PRIVS, DBA_SYS_PRIVS,
--                     DBA_TAB_PRIVS, DBA_OBJECTS, DBA_ERRORS

-- 1. Usuarios registrados en la instancia
SELECT
    username            AS usuario,
    account_status       AS estado_cuenta,
    created              AS fecha_creacion,
    last_login           AS ultimo_login,
    default_tablespace   AS tablespace_por_defecto,
    profile              AS perfil,
    oracle_maintained    AS mantenido_por_oracle
FROM dba_users
ORDER BY username;


-- 2. Nombres de usuario (para selectores en la interfaz)
SELECT username AS usuario
FROM dba_users
ORDER BY username;


-- 3. Roles disponibles en la instancia
SELECT
    role                    AS rol,
    password_required        AS requiere_password,
    authentication_type      AS tipo_autenticacion
FROM dba_roles
ORDER BY role;


-- 4. Roles otorgados a un usuario específico
SELECT
    grantee        AS usuario,
    granted_role    AS rol_otorgado,
    admin_option    AS con_admin_option,
    default_role    AS rol_por_defecto
FROM dba_role_privs
WHERE grantee = :usuario
ORDER BY granted_role;


-- 5. Usuarios y roles combinados (para el selector de la pestaña de privilegios)
SELECT username AS nombre, 'USUARIO' AS tipo
FROM dba_users
UNION ALL
SELECT role AS nombre, 'ROL' AS tipo
FROM dba_roles
ORDER BY tipo, nombre;


-- 6. Privilegios de sistema otorgados a un usuario o rol
SELECT
    grantee        AS otorgado_a,
    privilege       AS privilegio,
    admin_option    AS con_admin_option
FROM dba_sys_privs
WHERE grantee = :grantee
ORDER BY privilege;


-- 7. Privilegios sobre objetos otorgados a un usuario o rol
SELECT
    grantee      AS otorgado_a,
    owner         AS esquema,
    table_name    AS objeto,
    privilege     AS privilegio,
    grantable     AS puede_otorgar
FROM dba_tab_privs
WHERE grantee = :grantee
ORDER BY privilege;


-- 8. Objetos inválidos o con errores de compilación (excluye esquemas de Oracle)
SELECT
    owner              AS esquema,
    object_name         AS nombre_objeto,
    object_type         AS tipo_objeto,
    last_ddl_time       AS fecha_ultimo_ddl
FROM dba_objects
WHERE status = 'INVALID'
  AND owner NOT IN ('SYS', 'SYSTEM')
ORDER BY last_ddl_time DESC;


-- 9. Detalle de errores de compilación de un objeto inválido específico
SELECT
    line        AS linea,
    position     AS posicion,
    text         AS texto_error
FROM dba_errors
WHERE owner = :esquema
  AND name = :nombre_objeto
ORDER BY sequence;
